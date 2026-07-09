from pathlib import Path
import pytest
from agentmitosis.cloning import materialize_clone
from agentmitosis.inspector import inspect_workspace
from agentmitosis.io import read_json
from agentmitosis.safety import SafetyError

FIXTURE = Path(__file__).parent / "fixtures" / "sample_agent"


def test_clone_fixture_workspace(tmp_path):
    manifest = inspect_workspace(FIXTURE)
    metadata = materialize_clone(FIXTURE, manifest, "child-agent", tmp_path, tmp_path / "lineage.json")
    clone = tmp_path / "child-agent"
    assert (clone / "main.py").exists()
    assert not (clone / ".env").exists()
    assert (clone / ".agentmitosis-clone.json").exists()
    assert metadata.parent_manifest_hash == manifest.manifest_hash
    assert read_json(tmp_path / "lineage.json")["entries"][0]["clone_id"] == "child-agent"


def test_clone_rejects_existing_output(tmp_path):
    manifest = inspect_workspace(FIXTURE)
    (tmp_path / "child-agent").mkdir()
    with pytest.raises(SafetyError):
        materialize_clone(FIXTURE, manifest, "child-agent", tmp_path)
