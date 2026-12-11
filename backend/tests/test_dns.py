"""Tests du service de vérification DNS (resolver simulé)."""

from unittest.mock import MagicMock, patch

import dns.resolver

from apps.domains.services import check_dns, expected_dns


def _rrset(*values: str) -> list[MagicMock]:
    return [
        MagicMock(strings=[v.encode()])
        for v in values
    ]


class TestCheckDns:
    def test_all_records_present(self):
        mx = [MagicMock(exchange="mail.example.test.")]
        with patch("dns.resolver.resolve") as resolve:
            resolve.side_effect = [
                mx,  # MX
                _rrset("v=spf1 mx ~all"),  # TXT domaine
                _rrset("v=DKIM1; k=rsa; p=AAA"),  # TXT dkim
                _rrset("v=DMARC1; p=quarantine"),  # TXT dmarc
            ]
            result = check_dns("example.test")

        assert result["ok"] is True
        assert result["checks"]["mx"]["ok"] is True
        assert result["checks"]["spf"]["ok"] is True
        assert result["checks"]["dkim"]["ok"] is True
        assert result["checks"]["dmarc"]["ok"] is True

    def test_missing_records(self):
        with patch("dns.resolver.resolve", side_effect=dns.resolver.NoAnswer):
            result = check_dns("example.test")
        assert result["ok"] is False
        assert all(not c["ok"] for c in result["checks"].values())


class TestExpectedDns:
    def test_contains_mx_spf_dkim_dmarc(self):
        instr = expected_dns("example.test")
        assert instr["MX"][0]["value"] == "mail.example.test"
        txt_values = [t["value"] for t in instr["TXT"]]
        assert any(v.startswith("v=spf1") for v in txt_values)
        assert any("v=DMARC1" in v for v in txt_values)
