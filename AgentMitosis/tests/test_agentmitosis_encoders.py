from pathlib import Path
import pytest
from agentmitosis.encoders import get_encoder
from agentmitosis.encoders.dna import DNAEncoder
from agentmitosis.inspector import inspect_workspace

FIXTURE = Path(__file__).parent / "fixtures" / "sample_agent"


def test_registry_unknown_codec():
    with pytest.raises(ValueError):
        get_encoder("missing")


def test_markdown_encoder_includes_summary():
    manifest = inspect_workspace(FIXTURE)
    output = get_encoder("markdown").encode(manifest)
    assert "# Agent Manifest" in output
    assert "Manifest hash" in output


def test_dna_encoder_round_trip():
    manifest = inspect_workspace(FIXTURE)
    encoder = DNAEncoder()
    artifact = encoder.encode(manifest)
    decoded = encoder.decode(artifact)
    assert decoded["manifest_hash"] == manifest.manifest_hash
    assert "main.py" in decoded["files"]
