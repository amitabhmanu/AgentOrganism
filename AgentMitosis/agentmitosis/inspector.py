"""Workspace inspection."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from .classifier import DEFAULT_EXCLUDES, classify_file, should_exclude
from .hashing import file_sha256, manifest_hash
from .models import AgentManifest, CapabilityEntry, DependencyEntry, FileEntry, ToolEntry


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_requirement(line: str, source: str) -> DependencyEntry | None:
    text = line.strip()
    if not text or text.startswith("#"):
        return None
    text = text.split("#", 1)[0].strip()
    match = re.match(r"^([A-Za-z0-9_.-]+)\s*(.*)$", text)
    if not match:
        return None
    name = match.group(1)
    category = "test" if name.lower().startswith("pytest") else "runtime"
    return DependencyEntry(name=name, source=source, specifier=match.group(2).strip(), category=category)


def detect_dependencies(workspace: Path, file_paths: set[str]) -> list[DependencyEntry]:
    dependencies: list[DependencyEntry] = []
    if "requirements.txt" in file_paths:
        req_path = workspace / "requirements.txt"
        for line in req_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            dep = parse_requirement(line, "requirements.txt")
            if dep:
                dependencies.append(dep)
    if "pyproject.toml" in file_paths:
        dependencies.append(DependencyEntry("pyproject", "pyproject.toml", category="config"))
    if "package.json" in file_paths:
        dependencies.append(DependencyEntry("node-package", "package.json", category="config"))
    return sorted(dependencies, key=lambda dep: (dep.source, dep.name.lower()))


def detect_commands(file_paths: set[str], dependencies: list[DependencyEntry]) -> dict[str, list[str]]:
    has_tests = any(path.startswith("tests/") or Path(path).name.startswith("test_") for path in file_paths)
    has_pytest = any(dep.name.lower() == "pytest" for dep in dependencies)
    return {"test": ["python -m pytest"]} if has_tests or has_pytest else {}


def infer_capabilities(dependencies: list[DependencyEntry], file_paths: set[str]) -> list[CapabilityEntry]:
    dep_names = {dep.name.lower() for dep in dependencies}
    capabilities: list[CapabilityEntry] = []
    if "openai" in dep_names:
        capabilities.append(CapabilityEntry("llm_integration", "dependency", 0.9, ["OpenAI dependency detected"]))
    if "pytest" in dep_names or any(path.startswith("tests/") for path in file_paths):
        capabilities.append(CapabilityEntry("test_execution", "dependency", 0.9, ["pytest or tests detected"]))
    if "streamlit" in dep_names:
        capabilities.append(CapabilityEntry("ui_demo", "dependency", 0.8, ["streamlit dependency detected"]))
    if any("mcp" in path.lower() for path in file_paths):
        capabilities.append(CapabilityEntry("mcp_tooling", "file_layout", 0.7, ["MCP-related files detected"]))
    return sorted(capabilities, key=lambda cap: cap.name)


def detect_tools(file_paths: set[str]) -> list[ToolEntry]:
    return [
        ToolEntry("mcp-config", "mcp", path, description="MCP configuration detected")
        for path in sorted(file_paths)
        if "mcp" in path.lower() and path.endswith(".json")
    ]


def inspect_workspace(
    workspace: Path,
    *,
    name: str | None = None,
    exclude: list[str] | None = None,
    include_default_excludes: bool = True,
) -> AgentManifest:
    workspace = workspace.resolve()
    if not workspace.exists() or not workspace.is_dir():
        raise ValueError(f"Workspace does not exist: {workspace}")

    patterns = list(DEFAULT_EXCLUDES if include_default_excludes else [])
    if exclude:
        patterns.extend(exclude)

    files: list[FileEntry] = []
    for path in sorted(workspace.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(workspace).as_posix()
        excluded, reason = should_exclude(rel, patterns)
        if excluded:
            continue
        files.append(FileEntry(rel, classify_file(rel), path.stat().st_size, file_sha256(path), True, reason))

    file_paths = {entry.path for entry in files}
    dependencies = detect_dependencies(workspace, file_paths)
    commands = detect_commands(file_paths, dependencies)
    capabilities = infer_capabilities(dependencies, file_paths)
    tools = detect_tools(file_paths)
    summary = {
        "file_count": len(files),
        "included_file_count": len(files),
        "excluded_file_count": 0,
        "total_size_bytes": sum(entry.size_bytes for entry in files),
    }
    manifest = AgentManifest(
        agent_name=name or workspace.name,
        workspace=str(workspace),
        created_at=utc_now(),
        files=files,
        dependencies=dependencies,
        commands=commands,
        capabilities=capabilities,
        tools=tools,
        summary=summary,
    )
    manifest.manifest_hash = manifest_hash(manifest.to_dict())
    return manifest
