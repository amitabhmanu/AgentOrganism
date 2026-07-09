"""Dataclass models for AgentMitosis artifacts."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from typing import Any

SCHEMA_VERSION = "0.1"


def to_plain(value: Any) -> Any:
    if is_dataclass(value):
        return {k: to_plain(v) for k, v in asdict(value).items()}
    if isinstance(value, dict):
        return {k: to_plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_plain(item) for item in value]
    return value


@dataclass
class FileEntry:
    path: str
    kind: str
    size_bytes: int
    sha256: str
    included: bool = True
    reason: str = "included"


@dataclass
class DependencyEntry:
    name: str
    source: str
    specifier: str = ""
    category: str = "unknown"


@dataclass
class CapabilityEntry:
    name: str
    source: str
    confidence: float
    evidence: list[str] = field(default_factory=list)


@dataclass
class ToolEntry:
    name: str
    kind: str
    source: str
    domains: list[str] = field(default_factory=list)
    description: str = ""


@dataclass
class AgentManifest:
    agent_name: str
    workspace: str
    created_at: str
    files: list[FileEntry] = field(default_factory=list)
    dependencies: list[DependencyEntry] = field(default_factory=list)
    commands: dict[str, list[str]] = field(default_factory=dict)
    capabilities: list[CapabilityEntry] = field(default_factory=list)
    tools: list[ToolEntry] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)
    manifest_hash: str = ""
    schema_version: str = SCHEMA_VERSION
    artifact_type: str = "agent_manifest"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)


@dataclass
class EvaluationSummary:
    readiness: str = "not_evaluated"
    latest_result_path: str | None = None


@dataclass
class CloneMetadata:
    clone_id: str
    parent_workspace: str
    clone_workspace: str
    parent_manifest_hash: str
    clone_manifest_hash: str | None = None
    created_at: str = ""
    updated_at: str = ""
    status: str = "pending"
    specializations: list[str] = field(default_factory=list)
    evaluation: EvaluationSummary = field(default_factory=EvaluationSummary)
    schema_version: str = SCHEMA_VERSION
    artifact_type: str = "clone_metadata"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CloneMetadata":
        evaluation = data.get("evaluation") or {}
        return cls(
            clone_id=data["clone_id"],
            parent_workspace=data["parent_workspace"],
            clone_workspace=data["clone_workspace"],
            parent_manifest_hash=data["parent_manifest_hash"],
            clone_manifest_hash=data.get("clone_manifest_hash"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            status=data.get("status", "pending"),
            specializations=list(data.get("specializations", [])),
            evaluation=EvaluationSummary(
                readiness=evaluation.get("readiness", "not_evaluated"),
                latest_result_path=evaluation.get("latest_result_path"),
            ),
        )


@dataclass
class CloneSpec:
    clone_name: str
    source_workspace: str
    output_workspace: str
    parent_manifest_hash: str
    include: list[str] = field(default_factory=lambda: ["**/*"])
    exclude: list[str] = field(default_factory=list)
    codec: str | None = None
    specialization: str | None = None
    evaluate: bool = False
    created_at: str = ""
    schema_version: str = SCHEMA_VERSION
    artifact_type: str = "clone_spec"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)


@dataclass
class CommandResult:
    command: str
    cwd: str
    exit_code: int
    duration_seconds: float
    stdout: str = ""
    stderr: str = ""
    timed_out: bool = False


@dataclass
class CheckResult:
    name: str
    status: str
    message: str


@dataclass
class EvaluationResult:
    clone_id: str
    clone_workspace: str
    started_at: str
    completed_at: str
    readiness: str
    command_results: list[CommandResult] = field(default_factory=list)
    checks: list[CheckResult] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    schema_version: str = SCHEMA_VERSION
    artifact_type: str = "evaluation_result"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)


@dataclass
class LineageEntry:
    clone_id: str
    parent_workspace: str
    clone_workspace: str
    parent_manifest_hash: str
    clone_manifest_hash: str | None
    created_at: str
    updated_at: str
    status: str
    specializations: list[str] = field(default_factory=list)
    evaluation_readiness: str = "not_evaluated"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)


@dataclass
class EncodedArtifact:
    codec: str
    codec_version: str
    source_artifact_type: str
    source_manifest_hash: str
    created_at: str
    reversible: bool
    payload: str
    schema_version: str = SCHEMA_VERSION
    artifact_type: str = "encoded_artifact"

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)
