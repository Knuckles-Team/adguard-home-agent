# CONN-ADGUARD-HOME-AGENT — Verification plan

Governing specification: [spec.md](spec.md).

| Requirement | Verification target |
|---|---|
| `CONN-ADGUARD-HOME-AGENT-R001` | `tests/test_tls_profile.py` must observe verification on by default, a configured CA carried into the client trust, and no call to disable warnings. |
| `CONN-ADGUARD-HOME-AGENT-R002` | `tests/test_sdk_transport.py::test_client_is_the_sdk_base_client` and `::test_rate_limit_backoff_comes_from_the_sdk` must pass. |
| `CONN-ADGUARD-HOME-AGENT-R003` | `tests/test_sdk_transport.py::test_request_shapes_are_unchanged` must pass. |
| `CONN-ADGUARD-HOME-AGENT-R004` | `tests/test_sdk_transport.py::test_dependencies_come_from_the_sdk` must pass. |

The owner must retain failure evidence and use canonical lifecycle tooling to regenerate `status.json`.

## Adoption of scion-sdk 0.10.0 (`CONN-ADGUARD-HOME-AGENT-R005`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-ADGUARD-HOME-AGENT-R005` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Row test entries

- `CONN-ADGUARD-HOME-AGENT-R004.1`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved scion-sdk of 0.17 or newer, and imports the SDK RefusalError the connector's refusals ride on.
- `CONN-ADGUARD-HOME-AGENT-R006`: `tests/test_link_emission.py::test_a_rewrite_mints_the_shared_hostname_key_through_the_contract` — syncs recorded rewrites through the SDK runner and asserts the key node ids and `hasLinkKey` relationships match the contract's normalization of each domain; `::test_an_unusable_domain_is_refused_for_that_edge_not_the_run` asserts the per-edge refusal; `::test_the_rewrite_source_declares_a_peer_edge_of_the_contract` asserts the declaration; `::test_the_served_declaration_reads_back_with_its_edge` reads the served `connector://resources` declaration end to end and asserts the edge survives the round trip.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ADGUARD-HOME-AGENT-R004.1` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | `CONN-ADGUARD-HOME-AGENT-R004.1` (the bound test fails when a pin drops below the 0.17 floor or the lock resolves an older release) |
| `CONN-ADGUARD-HOME-AGENT-R006` | `CONN-ADGUARD-HOME-AGENT-R006` (a domain that is no key is refused for that edge) | n/a: the row reads only the record the source tool already returned | n/a: the key is a pure function of one record and holds no shared state | `CONN-ADGUARD-HOME-AGENT-R006` (one refused key leaves the record's other edges and every other record) | `CONN-ADGUARD-HOME-AGENT-R006` (the same record mints the same key node on every replay) | n/a: the sync budget of the SDK bounds the run and the row adds one key per record | n/a: the edge reads fields of records the read-only source tool already returned | `CONN-ADGUARD-HOME-AGENT-R006` (the bound test fails when the contract stops taking the declared class and role) |
