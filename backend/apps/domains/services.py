"""Vérification des enregistrements DNS d'un domaine (MX, SPF, DKIM, DMARC)."""

from __future__ import annotations

import dns.resolver
from django.conf import settings


def _txt_records(name: str) -> list[str]:
    try:
        answers = dns.resolver.resolve(name, "TXT", lifetime=5)
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers,
            dns.exception.Timeout):
        return []
    return [b"".join(r.strings).decode() for r in answers]


def check_dns(domain: str) -> dict:
    """Retourne l'état des enregistrements attendus pour `domain`."""
    result: dict = {"domain": domain, "checks": {}}

    try:
        mx = [str(r.exchange).rstrip(".") for r in
              dns.resolver.resolve(domain, "MX", lifetime=5)]
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers,
            dns.exception.Timeout):
        mx = []
    result["checks"]["mx"] = {"ok": bool(mx), "records": mx}

    txt = _txt_records(domain)
    spf = [t for t in txt if t.startswith("v=spf1")]
    result["checks"]["spf"] = {"ok": bool(spf), "records": spf}

    dkim_name = f"stalwart._domainkey.{domain}"
    dkim = _txt_records(dkim_name)
    result["checks"]["dkim"] = {
        "ok": any(t.startswith("v=DKIM1") for t in dkim),
        "records": dkim,
        "name": dkim_name,
    }

    dmarc = _txt_records(f"_dmarc.{domain}")
    result["checks"]["dmarc"] = {
        "ok": any(t.startswith("v=DMARC1") for t in dmarc),
        "records": dmarc,
    }

    result["ok"] = all(c["ok"] for c in result["checks"].values())
    return result


def expected_dns(domain: str) -> dict:
    """Enregistrements à publier chez le registrar pour `domain`."""
    hostname = f"mail.{domain}"
    return {
        "A": [{"name": hostname, "value": "<IP du VPS>"}],
        "MX": [{"name": domain, "value": hostname, "priority": 10}],
        "TXT": [
            {"name": domain, "value": "v=spf1 mx ~all"},
            {"name": f"stalwart._domainkey.{domain}",
             "value": "<clé DKIM affichée par Stalwart>"},
            {"name": f"_dmarc.{domain}",
             "value": "v=DMARC1; p=quarantine; rua=mailto:postmaster@%s" % domain},
        ],
        "PTR": [{"name": "<IP du VPS>", "value": hostname}],
        "note": "SPF ~all puis -all après rodage ; DMARC quarantine puis reject.",
    }
