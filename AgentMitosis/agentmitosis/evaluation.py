"""Clone evaluation."""

from __future__ import annotations

import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from .io import read_json, write_json
from .lineage import upsert_lineage
from .models import CheckResult, CloneMetadata, CommandResult, EvaluationResult, EvaluationSummary, LineageEntry


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def run_command(command: str, cwd: Path, timeout: int) -> CommandResult:
    started = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, shell=True)
        return CommandResult(command, str(cwd), result.returncode, time.perf_counter() - started, result.stdout, result.stderr, False)
    except subprocess.TimeoutExpired as exc:
        return CommandResult(command, str(cwd), 124, time.perf_counter() - started, exc.stdout or "", exc.stderr or "", True)


def load_metadata(clone_workspace: Path) -> CloneMetadata:
    return CloneMetadata.from_dict(read_json(clone_workspace / ".agentmitosis-clone.json"))


def evaluate_clone(
    clone_workspace: Path,
    commands: list[str] | None = None,
    timeout: int = 120,
    skip_commands: bool = False,
    lineage_path: Path | None = None,
) -> EvaluationResult:
    clone_workspace = clone_workspace.resolve()
    started = utc_now()
    checks: list[CheckResult] = []
    warnings: list[str] = []

    metadata_path = clone_workspace / ".agentmitosis-clone.json"
    checks.append(CheckResult("clone_workspace_exists", "passed" if clone_workspace.exists() else "failed", str(clone_workspace)))
    checks.append(CheckResult("clone_metadata_exists", "passed" if metadata_path.exists() else "failed", str(metadata_path)))
    metadata = load_metadata(clone_workspace) if metadata_path.exists() else None
    if metadata:
        metadata.status = "evaluating"
        metadata.updated_at = started
        metadata.evaluation = EvaluationSummary(readiness="evaluating", latest_result_path=None)
        write_json(metadata_path, metadata.to_dict())
        if lineage_path:
            upsert_lineage(lineage_path, LineageEntry(
                clone_id=metadata.clone_id,
                parent_workspace=metadata.parent_workspace,
                clone_workspace=metadata.clone_workspace,
                parent_manifest_hash=metadata.parent_manifest_hash,
                clone_manifest_hash=metadata.clone_manifest_hash,
                created_at=metadata.created_at,
                updated_at=metadata.updated_at,
                status="evaluating",
                specializations=metadata.specializations,
                evaluation_readiness="evaluating",
            ))

    if metadata and metadata.parent_manifest_hash:
        checks.append(CheckResult("manifest_linkage_exists", "passed", metadata.parent_manifest_hash))
    else:
        checks.append(CheckResult("manifest_linkage_exists", "failed", "parent manifest hash missing"))

    command_results: list[CommandResult] = []
    if not skip_commands:
        for command in commands or []:
            command_results.append(run_command(command, clone_workspace, timeout))
    elif not commands:
        warnings.append("Command execution skipped")

    if any(check.status == "failed" for check in checks) or any(result.exit_code != 0 for result in command_results):
        readiness = "failed"
    elif warnings:
        readiness = "ready_with_warnings"
    elif command_results or checks:
        readiness = "ready"
    else:
        readiness = "not_evaluated"

    completed = utc_now()
    result = EvaluationResult(
        clone_id=metadata.clone_id if metadata else clone_workspace.name,
        clone_workspace=str(clone_workspace),
        started_at=started,
        completed_at=completed,
        readiness=readiness,
        command_results=command_results,
        checks=checks,
        warnings=warnings,
    )
    eval_path = clone_workspace / ".agentmitosis" / "evaluation" / "latest.json"
    write_json(eval_path, result.to_dict())

    if metadata:
        metadata.status = "completed" if readiness != "failed" else "failed"
        metadata.updated_at = completed
        metadata.evaluation = EvaluationSummary(readiness=readiness, latest_result_path=str(eval_path))
        write_json(metadata_path, metadata.to_dict())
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
                evaluation_readiness=readiness,
            ))
    return result
