"""Encoder registry."""

from __future__ import annotations

from .base import Encoder
from .dna import DNAEncoder
from .manifest import ManifestEncoder
from .markdown import MarkdownEncoder

_ENCODERS: dict[str, type[Encoder]] = {
    "manifest": ManifestEncoder,
    "markdown": MarkdownEncoder,
    "dna": DNAEncoder,
}


def get_encoder(name: str) -> Encoder:
    try:
        return _ENCODERS[name]()
    except KeyError as exc:
        raise ValueError(f"Unknown codec: {name}") from exc


def list_codecs() -> list[str]:
    return sorted(_ENCODERS)
