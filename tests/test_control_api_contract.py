"""The control API contract: each write sends what the server reads."""

import asyncio
import json
import secrets
from typing import Any

import httpx
import pytest
from fastmcp import Client
from scion_sdk.connector import build_server

from adguard_home_agent import auth
from adguard_home_agent.api.api_client import Api

SCHEDULE = {"time_zone": "UTC", "mon": {"start": 0, "end": 3600000}}
STORED: dict[str, Any] = {
    "/control/access/list": {
        "allowed_clients": ["192.0.2.1"],
        "disallowed_clients": ["192.0.2.2"],
        "blocked_hosts": ["version.bind"],
    },
    "/control/blocked_services/get": {"schedule": SCHEDULE, "ids": ["old"]},
    "/control/clients": {
        "clients": [
            {
                "name": "tv",
                "ids": ["192.0.2.9"],
                "filtering_enabled": True,
                "blocked_services": ["games"],
                "safe_search": {"enabled": True, "bing": True},
            }
        ],
        "auto_clients": [],
    },
    "/control/filtering/status": {
        "filters": [{"url": "https://a.example/l", "name": "A", "enabled": False}],
        "whitelist_filters": None,
    },
    "/control/profile": {"name": "admin", "language": "en", "theme": "dark"},
    "/control/querylog/config": {
        "enabled": True,
        "interval": 1,
        "anonymize_client_ip": True,
        "ignored": ["private.example"],
        "ignored_enabled": True,
    },
    "/control/safesearch/status": {"enabled": True, "bing": True, "ecosia": True},
    "/control/stats/config": {
        "enabled": True,
        "interval": 1,
        "ignored": ["private.example"],
        "ignored_enabled": True,
    },
}


def _api(writes: list[tuple[str, str, Any]]) -> Api:
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if request.method == "GET":
            return httpx.Response(200, json=STORED[path])
        writes.append((request.method, path, json.loads(request.content)))
        return httpx.Response(200, text="OK")

    return Api("http://adguard.test", transport=httpx.MockTransport(handler))


WRITES: list[tuple[str, tuple[Any, ...], dict[str, Any], str, str, Any]] = [
    (
        "set_access_list",
        (),
        {"blocked_hosts": []},
        "POST",
        "/control/access/set",
        {
            "allowed_clients": ["192.0.2.1"],
            "disallowed_clients": ["192.0.2.2"],
            "blocked_hosts": [],
        },
    ),
    (
        "update_blocked_services",
        (["social"],),
        {},
        "PUT",
        "/control/blocked_services/update",
        {"schedule": SCHEDULE, "ids": ["social"]},
    ),
    (
        "update_client",
        ("tv", {"filtering_enabled": False, "safe_search": {"bing": False}}),
        {},
        "POST",
        "/control/clients/update",
        {
            "name": "tv",
            "data": {
                "name": "tv",
                "ids": ["192.0.2.9"],
                "filtering_enabled": False,
                "blocked_services": ["games"],
                "safe_search": {"enabled": True, "bing": False},
            },
        },
    ),
    (
        "set_filter_url_params",
        ("https://a.example/l", "B", False),
        {},
        "POST",
        "/control/filtering/set_url",
        {
            "url": "https://a.example/l",
            "whitelist": False,
            "data": {"name": "B", "url": "https://a.example/l", "enabled": False},
        },
    ),
    (
        "update_profile",
        ({"theme": "light"},),
        {},
        "PUT",
        "/control/profile/update",
        {"name": "admin", "language": "en", "theme": "light"},
    ),
    (
        "set_query_log_config",
        (False, 86400000, False),
        {},
        "PUT",
        "/control/querylog/config/update",
        {
            "enabled": False,
            "interval": 86400000,
            "anonymize_client_ip": False,
            "ignored": ["private.example"],
            "ignored_enabled": True,
        },
    ),
    (
        "set_stats_config",
        (86400000,),
        {},
        "PUT",
        "/control/stats/config/update",
        {
            "enabled": True,
            "interval": 86400000,
            "ignored": ["private.example"],
            "ignored_enabled": True,
        },
    ),
    (
        "update_safesearch_settings",
        (True,),
        {"bing": False},
        "PUT",
        "/control/safesearch/settings",
        {"enabled": True, "bing": False, "ecosia": True},
    ),
    (
        "update_rewrite",
        ({"domain": "a", "answer": "b"}, {"domain": "a", "answer": "c"}),
        {},
        "PUT",
        "/control/rewrite/update",
        {
            "target": {"domain": "a", "answer": "b"},
            "update": {"domain": "a", "answer": "c"},
        },
    ),
    (
        "_search_clients",
        ("192.0.2.9",),
        {},
        "POST",
        "/control/clients/search",
        {"clients": [{"id": "192.0.2.9"}]},
    ),
]


# spec: CONN-ADGUARD-HOME-AGENT-R008
@pytest.mark.parametrize(
    ("operation", "args", "kwargs", "method", "path", "body"),
    WRITES,
    ids=[case[0] for case in WRITES],
)
def test_a_write_sends_what_the_server_reads(
    operation, args, kwargs, method, path, body
):
    writes: list[tuple[str, str, Any]] = []
    getattr(_api(writes), operation)(*args, **kwargs)
    assert writes == [(method, path, body)]


# spec: CONN-ADGUARD-HOME-AGENT-R008
def test_a_write_to_an_unknown_target_sends_nothing():
    writes: list[tuple[str, str, Any]] = []
    api = _api(writes)
    with pytest.raises(ValueError, match="radio"):
        api.update_client("radio", {"filtering_enabled": False})
    with pytest.raises(ValueError, match="safe_browsing"):
        api.update_client("tv", {"safe_browsing": True})
    with pytest.raises(TypeError, match="safe_browsing"):
        api.add_client("radio", ["192.0.2.8"], safe_browsing=True)
    with pytest.raises(ValueError, match="filter list"):
        api.set_filter_url_params("https://b.example/l", "B", False)
    assert writes == []


# spec: CONN-ADGUARD-HOME-AGENT-R008
def test_an_unreadable_stored_object_stops_the_write():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.method)
        return httpx.Response(204)

    api = Api("http://adguard.test", transport=httpx.MockTransport(handler))
    with pytest.raises(ValueError, match="stored settings"):
        api.update_blocked_services(["social"])
    with pytest.raises(ValueError, match="stored settings"):
        api.set_access_list(blocked_hosts=["a.example"])
    assert set(seen) == {"GET"}


# spec: CONN-ADGUARD-HOME-AGENT-R008
def test_a_new_client_uses_its_own_blocked_services_when_named():
    writes: list[tuple[str, str, Any]] = []
    api = _api(writes)
    api.add_client("a", ["192.0.2.7"], blocked_services=["games"])
    api.add_client("b", ["192.0.2.8"])
    assert [w[2]["use_global_blocked_services"] for w in writes] == [False, True]
    assert writes[0][2]["blocked_services"] == ["games"]


# spec: CONN-ADGUARD-HOME-AGENT-R008
def test_a_text_document_is_returned_whole():
    document = "<plist>" + "x" * 5000 + "</plist>"
    api = Api(
        "http://adguard.test",
        transport=httpx.MockTransport(lambda _r: httpx.Response(200, text=document)),
    )
    assert api._get_doh_mobile_config("adguard.test", "tv").text == document


def _serve(monkeypatch, reply: Any, seen: list[str]):
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(f"{request.method} {request.url.path}")
        return httpx.Response(200, json=reply)

    class FakeApi(Api):
        def __init__(self, **kwargs: Any):
            super().__init__(**{**kwargs, "transport": httpx.MockTransport(handler)})

    monkeypatch.setattr(auth, "Api", FakeApi)
    monkeypatch.setenv("ADGUARD_URL", "http://adguard.test")
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    server = build_server(
        "adguard_home_agent", command_args=["--transport", "stdio"]
    )[1]

    def call(name: str, arguments: dict[str, Any]) -> Any:
        async def run() -> Any:
            async with Client(server) as client:
                return await client.call_tool(
                    name, arguments, meta={"arbora/approval_ref": "test-approval"}
                )

        return asyncio.run(run()).structured_content

    return call


# spec: CONN-ADGUARD-HOME-AGENT-R009
@pytest.mark.parametrize("verb", ["get", "head"])
def test_the_generic_reads_need_confirmation(monkeypatch, verb):
    seen: list[str] = []
    call = _serve(monkeypatch, {"ok": True}, seen)
    arguments = {"endpoint": "/control/logout"}
    refused = call(f"adguard_home_{verb}", arguments)
    assert refused["cancelled"] is True
    assert "/control/logout" in refused["operation"]
    assert seen == []
    call(f"adguard_home_{verb}", {**arguments, "confirm": True})
    assert seen == [f"{verb.upper()} /control/logout"]


# spec: CONN-ADGUARD-HOME-AGENT-R009
def test_no_tls_tool_returns_key_material(monkeypatch):
    minted = secrets.token_hex(16)
    reply = {
        "enabled": True,
        "server_name": "dns.example",
        "valid_pair": True,
        "private_key": minted,
        "certificate_chain": minted,
    }
    seen: list[str] = []
    call = _serve(monkeypatch, reply, seen)
    refused = call("adguard_home_configure_tls", {"config": {"enabled": True}})
    assert refused["cancelled"] is True
    assert seen == []
    for name, arguments in (
        ("adguard_home_get_tls_status", {}),
        ("adguard_home_validate_tls", {"config": {"enabled": True}, "confirm": True}),
        ("adguard_home_configure_tls", {"config": {"enabled": True}, "confirm": True}),
    ):
        served = call(name, arguments)
        assert served["server_name"] == "dns.example", name
        assert served["valid_pair"] is True, name
        assert minted not in str(served), name
    assert len(seen) == 3
