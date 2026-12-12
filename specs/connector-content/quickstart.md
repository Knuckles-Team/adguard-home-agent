# CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT — Quickstart

Governing spec: [spec.md](spec.md).

## Scenario 1: the served surface accounts for the whole upstream control API

Rows: `CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003` to
`CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.6`.

```bash
uv run --frozen --no-sync pytest tests/test_surface_contracts.py
```

Expected: every test passes (planned: the regenerating change adds
`tests/test_surface_contracts.py`; the scenario is red until then). The
client's `(verb, path)` set equals the pinned upstream control API route
table, each operation is served by exactly one typed tool with its
contract, link and location, and a second generation pass is
byte-identical to the committed surface.
