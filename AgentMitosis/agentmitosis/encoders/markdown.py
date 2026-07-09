"""Markdown report encoder."""

from __future__ import annotations

from .base import Encoder
from agentmitosis.models import AgentManifest


class MarkdownEncoder(Encoder):
    name = "markdown"
    reversible = False

    def encode(self, manifest: AgentManifest) -> str:
        lines = [
            f"# Agent Manifest: {manifest.agent_name}",
            "",
            f"- Workspace: `{manifest.workspace}`",
            f"- Manifest hash: `{manifest.manifest_hash}`",
            f"- Files: {manifest.summary.get('file_count', len(manifest.files))}",
            f"- Total size: {manifest.summary.get('total_size_bytes', 0)} bytes",
            "",
            "## Capabilities",
            "",
        ]
        if manifest.capabilities:
            for cap in manifest.capabilities:
                lines.append(f"- `{cap.name}` ({cap.source}, confidence {cap.confidence:.2f})")
        else:
            lines.append("- None detected")
        lines.extend(["", "## Commands", ""])
        if manifest.commands:
            for name, commands in manifest.commands.items():
                lines.append(f"- `{name}`: `{'; '.join(commands)}`")
        else:
            lines.append("- None detected")
        lines.extend(["", "## Files", ""])
        for entry in manifest.files[:100]:
            lines.append(f"- `{entry.path}` - {entry.kind} - {entry.size_bytes} bytes")
        if len(manifest.files) > 100:
            lines.append(f"- ... {len(manifest.files) - 100} more files")
        return "\n".join(lines) + "\n"
