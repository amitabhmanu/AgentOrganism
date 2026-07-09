"""Canonical JSON manifest encoder."""

from __future__ import annotations

import json

from .base import Encoder
from agentmitosis.models import AgentManifest


class ManifestEncoder(Encoder):
    name = "manifest"
    reversible = True

    def encode(self, manifest: AgentManifest) -> str:
        return json.dumps(manifest.to_dict(), indent=2, sort_keys=True, ensure_ascii=False) + "\n"

    def decode(self, artifact: str) -> dict:
        return json.loads(artifact)
