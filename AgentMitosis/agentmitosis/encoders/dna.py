"""Metaphorical DNA encoder for selected manifest payloads."""

from __future__ import annotations

import json

from .base import Encoder
from agentmitosis.models import AgentManifest

BITS_TO_BASE = {"00": "A", "01": "C", "10": "G", "11": "T"}
BASE_TO_BITS = {base: bits for bits, base in BITS_TO_BASE.items()}
HEADER = "AGENTMITOSIS-DNA v0.1"


def bytes_to_dna(data: bytes) -> str:
    bases = []
    for byte in data:
        bits = f"{byte:08b}"
        bases.extend(BITS_TO_BASE[bits[i:i + 2]] for i in range(0, 8, 2))
    return "".join(bases)


def dna_to_bytes(sequence: str) -> bytes:
    if any(base not in BASE_TO_BITS for base in sequence):
        raise ValueError("DNA payload must contain only A, C, G, and T")
    bits = "".join(BASE_TO_BITS[base] for base in sequence)
    if len(bits) % 8:
        raise ValueError("DNA payload bit length is not byte-aligned")
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


class DNAEncoder(Encoder):
    name = "dna"
    reversible = True

    def encode(self, manifest: AgentManifest) -> str:
        payload = {
            "schema_version": manifest.schema_version,
            "artifact_type": "agent_manifest_payload",
            "agent_name": manifest.agent_name,
            "manifest_hash": manifest.manifest_hash,
            "summary": manifest.summary,
            "files": [entry.path for entry in manifest.files],
            "capabilities": [cap.name for cap in manifest.capabilities],
            "commands": manifest.commands,
        }
        payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        dna = bytes_to_dna(payload_json.encode("utf-8"))
        return "\n".join([
            HEADER,
            f"source_manifest_hash={manifest.manifest_hash}",
            "payload_encoding=json-bytes-2bit",
            "---",
            dna,
            "",
        ])

    def decode(self, artifact: str) -> dict:
        lines = artifact.strip().splitlines()
        if not lines or lines[0] != HEADER:
            raise ValueError("Invalid DNA header")
        try:
            separator = lines.index("---")
        except ValueError as exc:
            raise ValueError("Missing DNA payload separator") from exc
        payload = "".join(lines[separator + 1:]).strip()
        return json.loads(dna_to_bytes(payload).decode("utf-8"))
