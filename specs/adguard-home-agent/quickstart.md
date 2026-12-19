# CONN-ADGUARD-HOME-AGENT — Quickstart

The shortest path that shows the served surface working as declared.

1. Install the connector: `uv sync --all-extras`.
2. Run the served proof: `uv run --frozen --no-sync pytest tests/test_served_effects.py`.
3. Scenario `tests/test_served_effects.py::test_every_served_tool_matches_the_effect_table` builds the served surface and asserts the served tool set equals the declared tool-to-effect table exactly: every write tool is served destructive with an explicit declaration on its client method, every read tool is served read-only, and the flagged configuration reads serve their closed named models.
