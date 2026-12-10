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

- `CONN-ADGUARD-HOME-AGENT-R004.1`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the connector's refusals ride on.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ADGUARD-HOME-AGENT-R004.1` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | n/a: the row reads a manifest and a lock, it takes no input | `CONN-ADGUARD-HOME-AGENT-R004.1` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
