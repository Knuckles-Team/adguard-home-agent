"""The rewrite record joins the network-edge link by its domain (CONN-ADGUARD-HOME-AGENT-R006)."""

from __future__ import annotations

import asyncio

import pytest
from link_support import sync_source
from scion_sdk.ingest import load_declaration
from scion_sdk.links import get_contract, normalize_key

PACKAGE = "adguard_home_agent"
SOURCE = "adguard-home-rewrites"
CONTRACT = "network-edge-link"


@pytest.mark.spec("CONN-ADGUARD-HOME-AGENT-R006")
def test_the_rewrite_source_declares_a_peer_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source(SOURCE)
    assert spec is not None and spec.record_type == "AdGuardRewrite"
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == (CONTRACT, "peer")
    assert (edge.relationship, edge.target_field) == ("hasLinkKey", "domain")


@pytest.mark.spec("CONN-ADGUARD-HOME-AGENT-R006")
async def test_a_rewrite_mints_the_shared_hostname_key_through_the_contract() -> None:
    contract = get_contract(CONTRACT)
    records = [
        {"domain": "App.Example.COM.", "answer": "192.0.2.10"},
        {"domain": "*.Example.com", "answer": "192.0.2.11"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    _, replay = await sync_source(PACKAGE, SOURCE, records)
    assert [e.id for e in replay[0].entities] == [e.id for e in changes.entities]
    keys = {e.id: e.properties for e in changes.entities if e.node_type == "LinkKey"}
    expected = {
        raw["domain"]: normalize_key(contract, raw["domain"]) for raw in records
    }
    assert expected == {
        "App.Example.COM.": "hostname:app.example.com",
        "*.Example.com": "hostname:*.example.com",
    }
    assert keys == {
        f"linkkey:{CONTRACT}:{key}": {"contract": CONTRACT, "key": key}
        for key in expected.values()
    }
    links = {
        (r.source.id, r.target)
        for r in changes.relationships
        if r.relationship == "hasLinkKey"
    }
    assert links == {
        (domain, f"linkkey:{CONTRACT}:{key}") for domain, key in expected.items()
    }


@pytest.mark.spec("CONN-ADGUARD-HOME-AGENT-R006")
async def test_an_unusable_domain_is_refused_for_that_edge_not_the_run() -> None:
    records = [
        {"domain": "has space.example.com", "answer": "192.0.2.12"},
        {"domain": "ok.example.com", "answer": "192.0.2.13"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "has space.example.com",
        "LINK_KEY_INVALID",
        CONTRACT,
    )
    (changes,) = batches
    assert {e.id for e in changes.entities if e.node_type == "LinkKey"} == {
        f"linkkey:{CONTRACT}:hostname:ok.example.com"
    }


@pytest.mark.spec("CONN-ADGUARD-HOME-AGENT-R006")
def test_the_served_declaration_reads_back_with_its_edge() -> None:
    """``connector://resources`` serves the declaration, edge included, and it parses again."""
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    async def read() -> str:
        server = build_server(
            PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
        )[1]
        async with Client(server) as client:
            return (await client.read_resource("connector://resources"))[0].text

    declaration = IngestSourceDeclaration.model_validate(
        json.loads(asyncio.run(read()))
    )
    served = declaration.source("adguard-home-rewrites")
    assert served is not None
    assert [(e.contract, e.role, e.relationship) for e in served.edges] == [
        ("network-edge-link", "peer", "hasLinkKey")
    ]
