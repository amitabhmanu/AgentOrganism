"""Safety and path validation helpers."""

from __future__ import annotations

import re
from pathlib import Path

SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


class SafetyError(ValueError):
    """Raised for unsafe paths or names."""


def validate_clone_name(name: str) -> str:
    if not name or not SAFE_NAME_RE.match(name) or name in {".", ".."}:
        raise SafetyError(f"Invalid clone name: {name!r}")
    return name


def validate_clone_output(source_workspace: Path, output_workspace: Path) -> Path:
    source = source_workspace.resolve()
    output = output_workspace.resolve()
    if output == source:
        raise SafetyError("Clone output must not equal source workspace")
    if source in output.parents:
        raise SafetyError("Clone output must not be inside the source workspace")
    if output.name == ".git" or any(parent.name == ".git" for parent in output.parents):
        raise SafetyError("Clone output must not be inside a .git directory")
    if output.exists():
        raise SafetyError(f"Clone output already exists: {output}")
    return output
