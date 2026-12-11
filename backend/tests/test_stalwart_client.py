"""Tests du client JMAP Stalwart (réponses HTTP simulées, pas de serveur requis)."""

from unittest.mock import MagicMock, patch

import pytest

from apps.stalwart.client import StalwartClient, StalwartError


def make_client() -> StalwartClient:
    return StalwartClient(
        base_url="https://stalwart:443",
        username="admin",
        password="secret",
        verify_tls=False,
    )


def jmap_response(body: dict) -> MagicMock:
    resp = MagicMock()
    resp.status_code = 200
    resp.json.return_value = {"methodResponses": [["x:Test", body, "c1"]]}
    return resp


def jmap_error(error_type: str, description: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = 200
    resp.json.return_value = {
        "methodResponses": [["error", {"type": error_type, "description": description}, "c1"]]
    }
    return resp


class TestCall:
    def test_sends_jmap_envelope(self):
        client = make_client()
        with patch("apps.stalwart.client.requests.post") as post:
            post.return_value = jmap_response({"ok": True})
            body = client.call("x:Domain/query", {"filter": {}})

        payload = post.call_args.kwargs["json"]
        assert payload["using"] == ["urn:ietf:params:jmap:core", "urn:stalwart:jmap"]
        assert payload["methodCalls"][0][0] == "x:Domain/query"
        assert post.call_args.kwargs["auth"] == ("admin", "secret")
        assert post.call_args.kwargs["verify"] is False
        assert body == {"ok": True}

    def test_raises_on_jmap_error(self):
        client = make_client()
        with patch("apps.stalwart.client.requests.post") as post:
            post.return_value = jmap_error("forbidden", "no rights")
            with pytest.raises(StalwartError, match="forbidden"):
                client.call("x:Domain/query", {})

    def test_raises_on_401(self):
        client = make_client()
        resp = MagicMock()
        resp.status_code = 401
        with (
            patch("apps.stalwart.client.requests.post", return_value=resp),
            pytest.raises(StalwartError, match="401"),
        ):
            client.call("x:Domain/query", {})


class TestDomains:
    def test_ensure_domain_returns_existing(self):
        client = make_client()
        with patch.object(client, "call") as call:
            call.side_effect = [
                {"ids": ["dom-1"]},  # query
            ]
            assert client.ensure_domain("example.test") == "dom-1"
            call.assert_called_once()

    def test_ensure_domain_creates_when_missing(self):
        client = make_client()
        with patch.object(client, "call") as call:
            call.side_effect = [
                {"ids": []},  # query -> absent
                {"created": {"d1": {"id": "dom-9"}}},  # set
            ]
            assert client.ensure_domain("example.test") == "dom-9"
            create_args = call.call_args_list[1].args[1]
            assert create_args["create"]["d1"]["name"] == "example.test"


class TestAccounts:
    def test_create_account_payload(self):
        client = make_client()
        with patch.object(client, "call") as call:
            call.return_value = {"created": {"a1": {"id": "acc-1"}}}
            account_id = client.create_account(
                "alice", "dom-1", "pw", quota_bytes=1024, aliases=["info@x.test"]
            )
        assert account_id == "acc-1"
        account = call.call_args.args[1]["create"]["a1"]
        assert account["@type"] == "User"
        assert account["name"] == "alice"
        assert account["domainId"] == "dom-1"
        assert account["credentials"] == {"0": {"@type": "Password", "secret": "pw"}}
        assert account["quotas"] == {"disk": 1024}
        assert account["aliases"] == {"0": {"address": "info@x.test"}}

    def test_create_account_refused_raises(self):
        client = make_client()
        with patch.object(client, "call") as call:
            call.return_value = {"notCreated": {"a1": {"type": "invalidArguments"}}}
            with pytest.raises(StalwartError):
                client.create_account("alice", "dom-1", "pw")
