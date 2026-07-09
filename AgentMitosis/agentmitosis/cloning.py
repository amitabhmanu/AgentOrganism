"""Clone materialization."""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

from .inspector import inspect_workspace
from .io import write_json
from .lineage import upsert_lineage
from .models import CloneMetadata, EvaluationSummary, LineageEntry
from .safety import validate_clone_name, validate_clone_output


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def materialize_clone(source_workspace: Path, manifest, clone_name: str, output_dir: Path, lineage_path: Path | None = None) -> CloneMetadata:
    validate_clone_name(clone_name)
    source_workspace = source_workspace.resolve()
    clone_workspace = validate_clone_output(source_workspace, output_dir / clone_name)
    clone_workspace.mkdir(parents=True)

    for entry in manifest.files:
        if not entry.included:
            continue
        source = source_workspace / entry.path
        target = clone_workspace / entry.path
        if not source.exists() or not source.is_file():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    now = utc_now()
    metadata = CloneMetadata(
        clone_id=clone_name,
        parent_workspace=str(source_workspace),
        clone_workspace=str(clone_workspace),
        parent_manifest_hash=manifest.manifest_hash,
        created_at=now,
        updated_at=now,
        status="cloning",
        evaluation=EvaluationSummary(),
    )
    write_json(clone_workspace / ".agentmitosis-clone.json", metadata.to_dict())

    clone_manifest = inspect_workspace(clone_workspace, name=clone_name)
    metadata.clone_manifest_hash = clone_manifest.manifest_hash
    metadata.status = "completed"
    metadata.updated_at = utc_now()
    write_json(clone_workspace / ".agentmitosis-clone.json", metadata.to_dict())

    if lineage_path:
        upsert_lineage(lineage_path, LineageEntry(
            clone_id=metadata.clone_id,
            parent_workspace=metadata.parent_workspace,
            clone_workspace=metadata.clone_workspace,
            parent_manifest_hash=metadata.parent_manifest_hash,
            clone_manifest_hash=metadata.clone_manifest_hash,
            created_at=metadata.created_at,
            updated_at=metadata.updated_at,
            status=metadata.status,
            specializations=metadata.specializations,
            evaluation_readiness=metadata.evaluation.readiness,
        ))
    return metadata
