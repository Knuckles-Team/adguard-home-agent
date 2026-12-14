"""Run one declared source of this connector through the SDK sync runner over recorded records."""

from __future__ import annotations

from collections.abc import Mapping
from types import SimpleNamespace
from typing import Any

from scion_sdk.ingest import load_declaration
from scion_sdk.ingest.model import ContractSource
from scion_sdk.ingest.source_sync import (
    SourceCheckpointState,
    SourceSyncReport,
    SourceSyncRunner,
)

CONTRACT = ContractSource(digest="a" * 64)


class _Session:
    """Serves the recorded records on the first call and nothing after."""

    def __init__(self, records: list[Mapping[str, Any]], records_path: str) -> None:
        self._records = records
        self._path = records_path
        self._served = False

    async def tool_is_read_only(self, name: str) -> bool:
        return True

    async def call_tool(self, name: str, arguments: Mapping[str, Any]) -> Any:
        found: Any = [] if self._served else list(self._records)
        self._served = True
        for part in reversed([p for p in self._path.split(".") if p]):
            found = {part: found}
        return found


class _Ingest:
    def __init__(self) -> None:
        self.batches: list[Any] = []

    async def submit(self, binding: Any, changes: Any) -> Any:
        self.batches.append(changes)
        return SimpleNamespace(batch_digest=f"digest-{len(self.batches)}")


class _Checkpoints:
    def __init__(self) -> None:
        self._stored: dict[tuple[str, str], tuple[Any, int]] = {}

    async def load(self, connector: str, source_id: str) -> Any:
        return self._stored.get(
            (connector, source_id),
            (SourceCheckpointState(connector=connector, source_id=source_id), 0),
        )

    async def store(self, state: Any, version: int) -> int:
        self._stored[(state.connector, state.source_id)] = (state, version + 1)
        return version + 1


async def sync_source(
    package: str, source_id: str, records: list[Mapping[str, Any]]
) -> tuple[SourceSyncReport, list[Any]]:
    """Sync ``source_id`` of ``package``'s declaration over ``records``.

    Returns the run report and the submitted change sets.
    """
    declaration = load_declaration(package)
    spec = declaration.source(source_id)
    assert spec is not None, f"{package} declares no source {source_id}"

    async def no_sleep(_seconds: float) -> None:
        return None

    ingest = _Ingest()
    runner = SourceSyncRunner(
        connector=declaration.connector,
        server=declaration.connector,
        session=_Session(records, spec.records_path),
        ingest=ingest,
        checkpoints=_Checkpoints(),
        contract=CONTRACT,
        sleep=no_sleep,
    )
    report = await runner.sync(spec, mode="full")
    return report, ingest.batches
