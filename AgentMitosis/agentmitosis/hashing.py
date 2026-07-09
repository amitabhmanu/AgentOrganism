"""Hashing and canonical JSON helpers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

VOLATILE_KEYS = {"created_at", "updated_at", "last_run_at", "manifest_hash"}


def strip_volatile(value: Any, volatile_keys: set[str] | None = None) -> Any:
    keys = volatile_keys or VOLATILE_KEYS
    if isinstance(value, dict):
        return {k: strip_volatile(v, keys) for k, v in value.items() if k not in keys}
    if isinstance(value, list):
        return [strip_volatile(item, keys) for item in value]
    return value


def canonical_json(value: Any, *, remove_volatile: bool = False) -> str:
    payload = strip_volatile(value) if remove_volatile else value
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_hash(manifest_dict: dict[str, Any]) -> str:
    return sha256_text(canonical_json(manifest_dict, remove_volatile=True))
