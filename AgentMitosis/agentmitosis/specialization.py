"""Minimal specialization pack support."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .evaluation import load_metadata
from .io import write_json


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def built_in_packs_dir() -> Path:
    return Path(__file__).parent / "packs"


def apply_pack(clone_workspace: Path, pack_name: str, packs_dir: Path | None = None) -> list[Path]:
    clone_workspace = clone_workspace.resolve()
    pack_root = (packs_dir or built_in_packs_dir()) / pack_name
    pack_json = pack_root / "pack.json"
    if not pack_json.exists():
        raise ValueError(f"Pack not found: {pack_name}")
    pack = json.loads(pack_json.read_text(encoding="utf-8"))
    metadata = load_metadata(clone_workspace)
    written: list[Path] = []
    instructions = pack.get("instructions")
    if instructions:
        source = pack_root / instructions
        target = clone_workspace / "docs" / f"AGENTMITOSIS_{pack_name.upper()}_INSTRUCTIONS.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(source, target)
            written.append(target)
    if pack_name not in metadata.specializations:
        metadata.specializations.append(pack_name)
    metadata.updated_at = utc_now()
    write_json(clone_workspace / ".agentmitosis-clone.json", metadata.to_dict())
    return written
