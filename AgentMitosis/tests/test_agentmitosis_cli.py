from pathlib import Path
import pytest
from agentmitosis.cli import main

FIXTURE = Path(__file__).parent / "fixtures" / "sample_agent"


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0


def test_cli_inspect_encode_clone_evaluate_lineage(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    manifest_path = tmp_path / "manifest.json"
    assert main(["inspect", "--workspace", str(FIXTURE), "--output", str(manifest_path)]) == 0
    assert manifest_path.exists()
    dna_path = tmp_path / "out.dna.txt"
    assert main(["encode", "--codec", "dna", "--manifest", str(manifest_path), "--output", str(dna_path)]) == 0
    assert dna_path.exists()
    assert main(["clone", "--name", "child-agent", "--workspace", str(FIXTURE), "--manifest", str(manifest_path), "--output-dir", str(tmp_path / "agents")]) == 0
    clone = tmp_path / "agents" / "child-agent"
    assert (clone / ".agentmitosis-clone.json").exists()
    assert main(["evaluate", "--workspace", str(FIXTURE), "--clone", str(clone), "--skip-commands"]) == 0
    assert main(["lineage", "--workspace", str(FIXTURE)]) == 0
