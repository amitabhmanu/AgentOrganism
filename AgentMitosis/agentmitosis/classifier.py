"""File classification and exclude rules."""

from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path

DEFAULT_EXCLUDES = [
    ".git/**", ".venv/**", "venv/**", "env/**", "__pycache__/**",
    ".pytest_cache/**", "node_modules/**", "dist/**", "build/**",
    "htmlcov/**", ".coverage", ".env", ".env.*", "*.pyc", "*.pyo",
    "*.pyd", "*.pem", "*.key", "*secret*", "*secrets*",
]

SOURCE_EXTENSIONS = {".py", ".js", ".ts", ".go", ".rs", ".java", ".cs"}
CONFIG_EXTENSIONS = {".json", ".toml", ".yaml", ".yml", ".ini", ".cfg"}
SCRIPT_EXTENSIONS = {".ps1", ".sh", ".bat", ".cmd"}
DOC_EXTENSIONS = {".md", ".rst", ".txt"}


def matches_pattern(path: str, pattern: str) -> bool:
    normalized = path.replace("\\", "/")
    return fnmatch(normalized, pattern) or fnmatch(Path(normalized).name, pattern)


def should_exclude(path: str, patterns: list[str] | None = None) -> tuple[bool, str]:
    for pattern in patterns or DEFAULT_EXCLUDES:
        if matches_pattern(path, pattern):
            return True, f"excluded by pattern {pattern}"
    lowered = path.lower()
    if "secret" in lowered or "secrets" in lowered:
        return True, "excluded by secret-like name"
    return False, "included"


def classify_file(path: str) -> str:
    normalized = path.replace("\\", "/")
    name = Path(normalized).name.lower()
    suffix = Path(normalized).suffix.lower()
    parts = normalized.lower().split("/")

    if should_exclude(normalized)[0]:
        if "secret" in normalized.lower() or name.startswith(".env") or suffix in {".pem", ".key"}:
            return "secret"
        if "node_modules" in parts or ".venv" in parts or "venv" in parts:
            return "vendor"
        return "generated"
    if "tests" in parts or name.startswith("test_") or name.endswith("_test.py") or ".test." in name:
        return "test"
    if "examples" in parts:
        return "example"
    if "docs" in parts or name.startswith("readme") or suffix in DOC_EXTENSIONS:
        return "docs"
    if suffix in SOURCE_EXTENSIONS:
        return "source"
    if suffix in CONFIG_EXTENSIONS or name in {"requirements.txt", "pytest.ini"}:
        return "config"
    if suffix in SCRIPT_EXTENSIONS or name.startswith("run_"):
        return "script"
    return "unknown"
