"""Client JMAP de gestion pour Stalwart Mail Server.

Toutes les communications avec Stalwart passent par cette classe :
endpoint POST {base}/jmap/ avec la capacité ``urn:stalwart:jmap``
(objets x:Domain, x:Account, …). Les secrets restent côté backend.
"""

from __future__ import annotations

import logging
import time
from typing import Any

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

JMAP_CORE = "urn:ietf:params:jmap:core"
JMAP_STALWART = "urn:stalwart:jmap"


class StalwartError(Exception):
    """Erreur de communication ou métier avec Stalwart."""


class StalwartClient:
    def __init__(
        self,
        base_url: str | None = None,
        username: str | None = None,
        password: str | None = None,
        verify_tls: bool | None = None,
        timeout: float | None = None,
    ):
        self.base_url = (base_url or settings.STALWART_API_URL).rstrip("/")
        self.auth = (
            username or settings.STALWART_ADMIN_USER,
            password or settings.STALWART_ADMIN_PASSWORD,
        )
        self.verify_tls = (
            settings.STALWART_VERIFY_TLS if verify_tls is None else verify_tls
        )
        self.timeout = timeout or settings.STALWART_TIMEOUT
        self._call_seq = 0

    # ------------------------------------------------------------------
    # Bas niveau : appel JMAP générique
    # ------------------------------------------------------------------
    def call(self, method: str, args: dict, *, retries: int = 2) -> dict:
        """Exécute un appel de méthode JMAP et retourne sa réponse.

        Lève StalwartError en cas d'échec réseau ou d'erreur de méthode.
        """
        self._call_seq += 1
        call_id = f"c{self._call_seq}"
        payload = {
            "methodCalls": [[method, args, call_id]],
            "using": [JMAP_CORE, JMAP_STALWART],
        }
        last_exc: Exception | None = None
        for attempt in range(retries + 1):
            try:
                resp = requests.post(
                    f"{self.base_url}/jmap/",
                    json=payload,
                    auth=self.auth,
                    verify=self.verify_tls,
                    timeout=self.timeout,
                )
                break
            except requests.RequestException as exc:  # pragma: no cover - réseau
                last_exc = exc
                if attempt < retries:
                    time.sleep(0.5 * (attempt + 1))
        else:
            raise StalwartError(f"Stalwart injoignable : {last_exc}")

        if resp.status_code == 401:
            raise StalwartError("Authentification Stalwart refusée (401).")
        if resp.status_code >= 400:
            raise StalwartError(
                f"Erreur HTTP {resp.status_code} de Stalwart : {resp.text[:500]}"
            )

        data = resp.json()
        method_responses = data.get("methodResponses", [])
        if not method_responses:
            raise StalwartError(f"Réponse JMAP vide : {data}")

        name, body, _ = method_responses[0]
        if name == "error":
            raise StalwartError(
                f"{method} -> {body.get('type')}: {body.get('description', '')}"
            )
        return body

    # ------------------------------------------------------------------
    # Domaines
    # ------------------------------------------------------------------
    def query_domain(self, name: str) -> str | None:
        """Retourne l'id Stalwart du domaine `name`, ou None."""
        result = self.call("x:Domain/query", {"filter": {"name": name}})
        ids = result.get("ids", [])
        return ids[0] if ids else None

    def ensure_domain(self, name: str) -> str:
        """Crée le domaine s'il n'existe pas (idempotent) et retourne son id."""
        existing = self.query_domain(name)
        if existing:
            return existing
        result = self.call(
            "x:Domain/set",
            {"create": {"d1": {"name": name, "enable": True}}},
        )
        created = result.get("created", {}).get("d1")
        if not created:
            raise StalwartError(f"Création du domaine refusée : {result}")
        return created["id"]

    def delete_domain(self, domain_id: str) -> None:
        self.call("x:Domain/set", {"destroy": [domain_id]})

    def set_domain_enabled(self, domain_id: str, enabled: bool) -> None:
        self.call(
            "x:Domain/set", {"update": {domain_id: {"enable": enabled}}}
        )

    # ------------------------------------------------------------------
    # Comptes
    # ------------------------------------------------------------------
    def query_account(self, local_part: str, domain_id: str) -> str | None:
        result = self.call(
            "x:Account/query",
            {"filter": {"name": local_part, "domainId": domain_id}},
        )
        ids = result.get("ids", [])
        return ids[0] if ids else None

    def get_account(self, account_id: str) -> dict | None:
        result = self.call(
            "x:Account/get",
            {
                "ids": [account_id],
                "properties": [
                    "name",
                    "domainId",
                    "emailAddress",
                    "quotas",
                    "usedDiskQuota",
                    "aliases",
                    "roles",
                ],
            },
        )
        items = result.get("list", [])
        return items[0] if items else None

    def create_account(
        self,
        local_part: str,
        domain_id: str,
        password: str,
        *,
        quota_bytes: int | None = None,
        aliases: list[str] | None = None,
    ) -> str:
        """Crée un compte utilisateur et retourne son id Stalwart."""
        # Encodage Stalwart : List<T> = objet indexé {"0": …, "1": …}
        account: dict[str, Any] = {
            "@type": "User",
            "name": local_part,
            "domainId": domain_id,
            "credentials": {"0": {"@type": "Password", "secret": password}},
        }
        if quota_bytes is not None:
            account["quotas"] = {"disk": quota_bytes}
        if aliases:
            account["aliases"] = {
                str(i): {"address": a} for i, a in enumerate(aliases)
            }

        result = self.call("x:Account/set", {"create": {"a1": account}})
        created = result.get("created", {}).get("a1")
        if not created:
            raise StalwartError(f"Création du compte refusée : {result}")
        return created["id"]

    def update_account(self, account_id: str, patch: dict) -> None:
        result = self.call("x:Account/set", {"update": {account_id: patch}})
        if rejected := result.get("notUpdated"):
            raise StalwartError(f"Mise à jour du compte refusée : {rejected}")

    def delete_account(self, account_id: str) -> None:
        self.call("x:Account/set", {"destroy": [account_id]})

    def set_account_password(self, account_id: str, password: str) -> None:
        self.update_account(
            account_id,
            {"credentials": {"0": {"@type": "Password", "secret": password}}},
        )

    def set_account_quota(self, account_id: str, quota_bytes: int) -> None:
        self.update_account(account_id, {"quotas": {"disk": quota_bytes}})

    def set_account_aliases(self, account_id: str, aliases: list[str]) -> None:
        """Remplace les alias du compte. Format Stalwart :
        {"0": {"name": <partie locale>, "domainId": <id du domaine>}}"""
        domain_ids: dict[str, str] = {}
        entries = {}
        for i, address in enumerate(aliases):
            local, _, domain = address.partition("@")
            if domain not in domain_ids:
                domain_ids[domain] = self.ensure_domain(domain)
            entries[str(i)] = {"name": local, "domainId": domain_ids[domain]}
        self.update_account(account_id, {"aliases": entries})

    # ------------------------------------------------------------------
    # Santé
    # ------------------------------------------------------------------
    def health(self) -> dict:
        """Vérifie la session JMAP (annonce des capacités du serveur)."""
        try:
            resp = requests.get(
                f"{self.base_url}/.well-known/jmap",
                auth=self.auth,
                verify=self.verify_tls,
                timeout=self.timeout,
            )
            if resp.status_code < 400:
                return {"ok": True, "capabilities": list(resp.json().get("capabilities", {}))}
            return {"ok": False, "status": resp.status_code}
        except requests.RequestException as exc:
            return {"ok": False, "error": str(exc)}
