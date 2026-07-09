from __future__ import annotations
from pathlib import Path
from .constants import ARTIFACT_DIR
from .errors import ValidationError

def normalize_path(path: Path | str) -> str:
    return Path(path).as_posix()

def organism_dir(workspace: Path) -> Path:
    return workspace.resolve() / ARTIFACT_DIR

def ensure_under(path: Path, root: Path) -> Path:
    resolved, base = path.resolve(), root.resolve()
    if resolved != base and base not in resolved.parents:
        raise ValidationError(f"Path {resolved} is outside {base}")
    return resolved

def task_dir(workspace: Path, task_id: str) -> Path:
    return organism_dir(workspace) / "tasks" / task_id.replace("/", "-").replace("\\", "-")
