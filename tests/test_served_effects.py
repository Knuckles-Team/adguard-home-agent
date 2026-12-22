"""The served surface: every tool's effect, declared and enumerated.

Row CONN-ADGUARD-HOME-AGENT-R007: every read tool returning configuration or
credential-capable data has a closed named output model; value-bearing tools
are destructive; every write tool is explicitly declared destructive. The
table below is the explicit tool-to-effect table over ALL served tools: a
tool that leaves the table, or an annotation that leaves the table, fails.
"""

import asyncio
import json
import secrets
import sys
from typing import Any
from unittest.mock import patch

import httpx
import pytest
from fastmcp import Client
from scion_sdk.connector import build_server
from scion_sdk.ingest import load_declaration
from scion_sdk.mcp.destructive import is_declared_destructive

from adguard_home_agent import auth
from adguard_home_agent.api.api_client import Api
from adguard_home_agent.closed_views import (
    AppleProfileReceipt,
    QueryLogConfigView,
    StatsConfigView,
    TlsView,
)

#: The explicit tool-to-effect table over ALL served tools:
#: tool name -> (read_only_hint, destructive_hint, the Api method behind it).
#: Reads stay reads; every write and every value-bearing read is served
#: destructive and NOT read-only (the declaration decides, never the name);
#: the four flagged configuration reads and the TLS receipt serve closed
#: named models.
EFFECT_TABLE: dict[str, tuple[bool, bool, str]] = {
    # Provably clean reads, served read-only.
    "adguard_home_access_list": (True, False, "access_list"),
    "adguard_home_check_host_filtering": (True, False, "check_host_filtering"),
    "adguard_home_find_active_dhcp": (False, True, "_find_active_dhcp"),
    "adguard_home_get": (False, True, "get"),
    "adguard_home_get_all_blocked_services": (True, False, "get_all_blocked_services"),
    "adguard_home_get_blocked_services_list": (
        True,
        False,
        "get_blocked_services_list",
    ),
    "adguard_home_get_dhcp_interfaces": (True, False, "get_dhcp_interfaces"),
    "adguard_home_get_dhcp_status": (True, False, "get_dhcp_status"),
    "adguard_home_get_dns_info": (True, False, "get_dns_info"),
    "adguard_home_get_filtering_status": (True, False, "get_filtering_status"),
    "adguard_home_get_parental_status": (True, False, "get_parental_status"),
    "adguard_home_get_profile": (True, False, "get_profile"),
    "adguard_home_get_query_log": (True, False, "get_query_log"),
    "adguard_home_get_rewrite_settings": (True, False, "get_rewrite_settings"),
    "adguard_home_get_safebrowsing_status": (
        True,
        False,
        "get_safebrowsing_status",
    ),
    "adguard_home_get_safesearch_status": (True, False, "get_safesearch_status"),
    "adguard_home_get_stats": (True, False, "get_stats"),
    "adguard_home_get_tls_status": (True, False, "_get_tls_status"),
    "adguard_home_get_version": (True, False, "get_version"),
    "adguard_home_head": (False, True, "head"),
    "adguard_home_list_clients": (True, False, "list_clients"),
    "adguard_home_list_rewrites": (True, False, "list_rewrites"),
    "adguard_home_test_upstream_dns": (False, True, "_test_upstream_dns"),
    "adguard_home_validate_tls": (False, True, "_validate_tls"),
    "adguard_home_search_clients": (True, False, "_search_clients"),
    # Configuration reads with closed named models, served read-only.
    "adguard_home_get_query_log_config": (True, False, "_get_query_log_config"),
    "adguard_home_get_stats_config": (True, False, "_get_stats_config"),
    # Writes whose names carry no write token: served destructive, gated.
    "adguard_home_clear_cache": (False, True, "_clear_cache"),
    "adguard_home_clear_query_log": (False, True, "_clear_query_log"),
    "adguard_home_configure_tls": (False, True, "_configure_tls"),
    "adguard_home_refresh_filters": (False, True, "_refresh_filters"),
    "adguard_home_set_access_list": (False, True, "set_access_list"),
    # Value-bearing: free-form Apple profile documents, destructive, gated.
    "adguard_home_get_doh_mobile_config": (False, True, "_get_doh_mobile_config"),
    "adguard_home_get_dot_mobile_config": (False, True, "_get_dot_mobile_config"),
    # Writes, served destructive and gated.
    "adguard_home_add_client": (False, True, "add_client"),
    "adguard_home_add_dhcp_static_lease": (False, True, "add_dhcp_static_lease"),
    "adguard_home_add_filter_url": (False, True, "add_filter_url"),
    "adguard_home_add_rewrite": (False, True, "add_rewrite"),
    "adguard_home_delete": (False, True, "delete"),
    "adguard_home_delete_client": (False, True, "delete_client"),
    "adguard_home_delete_rewrite": (False, True, "delete_rewrite"),
    "adguard_home_disable_parental_control": (
        False,
        True,
        "disable_parental_control",
    ),
    "adguard_home_disable_safebrowsing": (False, True, "disable_safebrowsing"),
    "adguard_home_enable_parental_control": (False, True, "enable_parental_control"),
    "adguard_home_enable_safebrowsing": (False, True, "enable_safebrowsing"),
    "adguard_home_login": (False, True, "login"),
    "adguard_home_logout": (False, True, "_logout"),
    "adguard_home_patch": (False, True, "patch"),
    "adguard_home_post": (False, True, "post"),
    "adguard_home_put": (False, True, "put"),
    "adguard_home_remove_dhcp_static_lease": (
        False,
        True,
        "remove_dhcp_static_lease",
    ),
    "adguard_home_remove_filter_url": (False, True, "remove_filter_url"),
    "adguard_home_request": (False, True, "request"),
    "adguard_home_reset_dhcp": (False, True, "reset_dhcp"),
    "adguard_home_reset_dhcp_leases": (False, True, "reset_dhcp_leases"),
    "adguard_home_reset_stats": (False, True, "reset_stats"),
    "adguard_home_set_dhcp_config": (False, True, "set_dhcp_config"),
    "adguard_home_set_dns_config": (False, True, "set_dns_config"),
    "adguard_home_set_filter_url_params": (False, True, "set_filter_url_params"),
    "adguard_home_set_filtering_config": (False, True, "set_filtering_config"),
    "adguard_home_set_filtering_rules": (False, True, "set_filtering_rules"),
    "adguard_home_set_protection": (False, True, "set_protection"),
    "adguard_home_set_query_log_config": (False, True, "set_query_log_config"),
    "adguard_home_set_stats_config": (False, True, "set_stats_config"),
    "adguard_home_update_blocked_services": (False, True, "update_blocked_services"),
    "adguard_home_update_client": (False, True, "update_client"),
    "adguard_home_update_dhcp_static_lease": (
        False,
        True,
        "update_dhcp_static_lease",
    ),
    "adguard_home_update_profile": (False, True, "update_profile"),
    "adguard_home_update_rewrite": (False, True, "update_rewrite"),
    "adguard_home_update_rewrite_settings": (
        False,
        True,
        "update_rewrite_settings",
    ),
    "adguard_home_update_safesearch_settings": (
        False,
        True,
        "update_safesearch_settings",
    ),
}

_QUERY_LOG_FIELDS = {
    "enabled",
    "interval",
    "anonymize_client_ip",
    "ignored",
    "ignored_enabled",
}
_STATS_FIELDS = {"enabled", "interval", "ignored", "ignored_enabled"}
_RECEIPT_FIELDS = {"status", "content_type", "text"}
_TLS_FIELDS = {
    "enabled",
    "server_name",
    "force_https",
    "port_https",
    "port_dns_over_tls",
    "port_dns_over_quic",
    "port_dnscrypt",
    "serve_plain_dns",
    "certificate_path",
    "valid_cert",
    "valid_chain",
    "valid_pair",
    "subject",
    "issuer",
    "not_before",
    "not_after",
    "dns_names",
    "warning_validation",
}

#: The served shape of every flagged tool: exact field names of its closed
#: named model. No field is named secret, token, password, key or credential.
CLOSED_MODELS: dict[str, set[str]] = {
    "adguard_home_get_query_log_config": _QUERY_LOG_FIELDS,
    "adguard_home_get_stats_config": _STATS_FIELDS,
    "adguard_home_get_doh_mobile_config": _RECEIPT_FIELDS,
    "adguard_home_get_dot_mobile_config": _RECEIPT_FIELDS,
    "adguard_home_configure_tls": _TLS_FIELDS,
    "adguard_home_get_tls_status": _TLS_FIELDS,
    "adguard_home_validate_tls": _TLS_FIELDS,
}

_FORBIDDEN_FIELD_WORDS = ("secret", "token", "password", "key", "credential")


def _server():
    with patch.object(sys, "argv", ["adguard-home-agent", "--transport", "stdio"]):
        return build_server(
            "adguard_home_agent", command_args=["--transport", "stdio"]
        )[1]


def _served() -> dict[str, Any]:
    async def _list():
        async with Client(_server()) as client:
            return {tool.name: tool for tool in await client.list_tools()}

    return asyncio.run(_list())


def _fake_api(monkeypatch, payload: Any) -> None:
    """Point the client factory at a real Api on a mocked transport."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    class FakeApi(Api):
        def __init__(self, **kwargs: Any):
            kwargs["transport"] = httpx.MockTransport(handler)
            super().__init__(**kwargs)

    monkeypatch.setattr(auth, "Api", FakeApi)
    monkeypatch.setenv("ADGUARD_URL", "http://adguard.test")
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_every_served_tool_matches_the_effect_table():
    served = _served()
    assert set(served) == set(EFFECT_TABLE), (
        "the served surface must equal the declared effect table exactly; "
        f"missing: {sorted(set(EFFECT_TABLE) - set(served))}, "
        f"unexpected: {sorted(set(served) - set(EFFECT_TABLE))}"
    )
    for name, (read_only, destructive, _method) in EFFECT_TABLE.items():
        tool = served[name]
        assert tool.annotations is not None, (
            f"{name}: no annotations (no declared effect)"
        )
        assert tool.annotations.read_only_hint is read_only, name
        assert tool.annotations.destructive_hint is destructive, name


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_every_destructive_tool_carries_an_explicit_declaration():
    for name, (_read_only, destructive, method_name) in EFFECT_TABLE.items():
        if not destructive:
            continue
        method = getattr(Api, method_name)
        assert is_declared_destructive(method), (
            f"{name}: Api.{method_name} has no explicit @destructive_operation declaration"
        )


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_the_config_reads_serve_closed_named_models():
    served = _served()
    for name, fields in CLOSED_MODELS.items():
        tool = served[name]
        # The served effect is the declared one (the enumeration test holds
        # the table to the served surface); what this test holds is the
        # served shape: the closed model, exactly its allowlisted fields.
        read_only, destructive, _method = EFFECT_TABLE[name]
        assert tool.annotations.read_only_hint is read_only, name
        assert tool.annotations.destructive_hint is destructive, name
        schema = tool.output_schema or {}
        properties = schema.get("properties") or {}
        assert set(properties) == fields, f"{name}: served fields differ from the model"
        assert schema.get("additionalProperties") is not True, (
            f"{name}: the served schema is open (additionalProperties)"
        )
        for field in sorted(fields):
            folded = field.casefold()
            assert not any(word in folded for word in _FORBIDDEN_FIELD_WORDS), (
                f"{name}: model field {field!r} is secret-shaped"
            )


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_a_new_upstream_field_cannot_leak_through_a_closed_model():
    minted = secrets.token_hex(16)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "enabled": True,
                "interval": 240,
                "anonymize_client_ip": False,
                "ignored": [],
                "ignored_enabled": True,
                "session_token": minted,
            },
        )

    api = Api(
        "http://adguard.test", "user", "pass", transport=httpx.MockTransport(handler)
    )
    view = api._get_query_log_config()
    assert isinstance(view, QueryLogConfigView)
    assert set(view.model_dump()) == _QUERY_LOG_FIELDS
    assert minted not in view.model_dump_json(), "a new upstream field leaked"

    leaked = {
        "status": "ok",
        "content_type": "text/xml",
        "text": "<plist/>",
        "api_key": minted,
    }
    receipt = AppleProfileReceipt.from_upstream(leaked)
    assert set(receipt.model_dump()) == _RECEIPT_FIELDS
    assert minted not in receipt.model_dump_json()

    stats = StatsConfigView.from_upstream(
        {
            "enabled": True,
            "interval": 24,
            "ignored": [],
            "ignored_enabled": False,
            "secret_key": minted,
        }
    )
    assert set(stats.model_dump()) == _STATS_FIELDS
    assert minted not in stats.model_dump_json()

    tls = TlsView.from_upstream(
        {"enabled": True, "private_key": minted, "certificate_chain": minted}
    )
    assert tls.enabled is True
    assert set(tls.model_dump()) == _TLS_FIELDS
    assert minted not in tls.model_dump_json()


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_a_modeled_tool_returns_the_model_not_the_raw_payload(monkeypatch):
    minted = secrets.token_hex(16)
    _fake_api(
        monkeypatch,
        {
            "enabled": True,
            "interval": 240,
            "anonymize_client_ip": False,
            "ignored": [],
            "ignored_enabled": True,
            "session_token": minted,
        },
    )

    async def _call():
        async with Client(_server()) as client:
            return await client.call_tool("adguard_home_get_query_log_config", {})

    result = asyncio.run(_call()).structured_content
    assert set(result) == _QUERY_LOG_FIELDS, (
        "the served tool must return the closed model, never the raw upstream payload"
    )
    assert minted not in str(result), "a new upstream field leaked through the tool"


# spec: CONN-ADGUARD-HOME-AGENT-R007
def test_a_destructive_call_is_refused_without_confirmation(monkeypatch):
    _fake_api(monkeypatch, {"ok": True})

    async def _call(name: str, arguments: dict[str, Any]):
        async with Client(_server()) as client:
            # The approval receipt admits the call past the gateway approval
            # layer; what this test proves is the SDK confirmation gate the
            # tool itself runs before its client call.
            return await client.call_tool(
                name, arguments, meta={"arbora/approval_ref": "test-approval"}
            )

    refused = asyncio.run(_call("adguard_home_set_protection", {"enabled": True}))
    assert refused.structured_content.get("cancelled") is True, (
        "a generated write ran unconfirmed"
    )
    assert refused.structured_content.get("operation") == "set_protection"

    done = asyncio.run(
        _call("adguard_home_set_protection", {"enabled": True, "confirm": True})
    )
    assert done.structured_content == {"ok": True}, (
        "a confirmed generated write did not run"
    )

    refused = asyncio.run(_call("adguard_home_clear_cache", {}))
    assert refused.structured_content.get("cancelled") is True, (
        "a hand write ran unconfirmed"
    )
    assert refused.structured_content.get("operation") == "clear_cache"

    done = asyncio.run(_call("adguard_home_clear_cache", {"confirm": True}))
    assert done.structured_content == {"ok": True}, "a confirmed hand write did not run"

    refused = asyncio.run(
        _call(
            "adguard_home_get_doh_mobile_config",
            {"host": "adguard.test", "client_id": "c"},
        )
    )
    assert refused.structured_content.get("cancelled") is True, (
        "a value-bearing tool ran unconfirmed"
    )
    assert refused.structured_content.get("operation") == "get_doh_mobile_config"


# spec: CONN-ADGUARD-HOME-AGENT-R010
@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("adguard_home_test_upstream_dns", {"upstreams": ["dns.example"]}),
        ("adguard_home_validate_tls", {"config": {"enabled": True}}),
        ("adguard_home_find_active_dhcp", {"interface": "eth0"}),
    ],
)
def test_a_post_that_changes_no_setting_still_needs_confirmation(
    monkeypatch, name, arguments
):
    _fake_api(monkeypatch, {"enabled": True})

    async def _call(extra: dict[str, Any]):
        async with Client(_server()) as client:
            return await client.call_tool(
                name,
                {**arguments, **extra},
                meta={"arbora/approval_ref": "test-approval"},
            )

    refused = asyncio.run(_call({})).structured_content
    assert refused["cancelled"] is True, name
    done = asyncio.run(_call({"confirm": True})).structured_content
    assert done["enabled"] is True, name


# spec: CONN-ADGUARD-HOME-AGENT-R011
def test_a_client_search_is_a_read_and_asks_for_nothing(monkeypatch):
    _fake_api(monkeypatch, [{"192.0.2.9": {"name": "printer"}}])

    async def _call():
        async with Client(_server()) as client:
            return await client.call_tool(
                "adguard_home_search_clients", {"query": "192.0.2.9"}
            )

    served = asyncio.run(_call()).structured_content
    assert served == {"result": [{"192.0.2.9": {"name": "printer"}}]}


# spec: CONN-ADGUARD-HOME-AGENT-R010
@pytest.mark.parametrize("stored", [[{"domain": "a.example", "answer": "192.0.2.1"}], []])
def test_the_rewrite_list_is_served_with_its_length(monkeypatch, stored):
    _fake_api(monkeypatch, stored)

    async def _call():
        async with Client(_server()) as client:
            return await client.call_tool("adguard_home_list_rewrites", {})

    served = asyncio.run(_call()).structured_content
    assert served["count"] == len(stored)
    source = load_declaration("adguard_home_agent").source("adguard-home-rewrites")
    assert source is not None
    assert served[source.records_path] == served["result"], "the source reads another field"
    assert [r["domain"] for r in served["result"]] == [
        r["domain"] for r in stored
    ]


def test_upstream_dns():
    """The upstream-DNS test operation, restored under its original name.

    The base served this operation as the public client method
    ``test_upstream_dns``; row CONN-ADGUARD-HOME-AGENT-R007 privated it
    (``_test_upstream_dns``) so the hand-registered tool
    ``adguard_home_test_upstream_dns`` serves it. This test
    restores the name as a real test of the operation's original contract:
    it POSTs the upstreams to the control endpoint under the ``upstream_dns``
    key and returns the upstream's answer unchanged.
    """
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"upstreams": {"dns.example": "ok"}})

    api = Api("http://adguard.test", transport=httpx.MockTransport(handler))
    result = api._test_upstream_dns(["dns.example"])
    assert result == {"upstreams": {"dns.example": "ok"}}, (
        "the operation must return the upstream's test result unchanged"
    )
    assert len(seen) == 1, "the operation must make exactly one upstream call"
    request = seen[0]
    assert request.method == "POST"
    assert request.url.path == "/control/test_upstream_dns"
    assert json.loads(request.content) == {
        "upstream_dns": ["dns.example"],
        "bootstrap_dns": [],
    }, "the request must carry the two fields the server requires"
