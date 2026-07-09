"""Lineage store helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .io import read_json, write_json
from .models import LineageEntry


def empty_store() -> dict[str, Any]:
    return {"schema_version": "0.1", "artifact_type": "lineage_store", "entries": []}


def load_lineage(path: Path) -> dict[str, Any]:
    if not path.exists():
        return empty_store()
    return read_json(path)


def upsert_lineage(path: Path, entry: LineageEntry) -> dict[str, Any]:
    store = load_lineage(path)
    entries = [item for item in store.get("entries", []) if item.get("clone_id") != entry.clone_id]
    entries.append(entry.to_dict())
    entries.sort(key=lambda item: item["clone_id"])
    store["entries"] = entries
    write_json(path, store)
    return store


def render_lineage(store: dict[str, Any]) -> str:
    entries = store.get("entries", [])
    if not entries:
        return "No lineage entries found."
    lines = ["Clone ID      Status      Readiness        Specializations"]
    for entry in entries:
        specs = ",".join(entry.get("specializations", [])) or "-"
        lines.append(
            f"{entry.get('clone_id', '-'):<13} {entry.get('status', '-'):<11} "
            f"{entry.get('evaluation_readiness', '-'):<16} {specs}"
        )
    return "\n".join(lines)
