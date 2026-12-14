"""The rewrite record joins the network-edge link by its domain (CONN-ADGUARD-HOME-AGENT-R006)."""

from __future__ import annotations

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
