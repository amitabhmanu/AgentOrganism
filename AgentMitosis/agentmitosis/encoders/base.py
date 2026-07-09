"""Encoder base classes."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from agentmitosis.models import AgentManifest


class Encoder(ABC):
    name: str
    reversible: bool = False

    @abstractmethod
    def encode(self, manifest: AgentManifest) -> str:
        raise NotImplementedError

    def decode(self, artifact: str) -> dict[str, Any]:
        raise NotImplementedError(f"Codec {self.name} is not reversible")
