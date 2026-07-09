from pathlib import Path
from agentmitosis.cloning import materialize_clone
from agentmitosis.evaluation import evaluate_clone
from agentmitosis.inspector import inspect_workspace

FIXTURE = Path(__file__).parent / "fixtures" / "sample_agent"


def make_clone(tmp_path):
    manifest = inspect_workspace(FIXTURE)
    materialize_clone(FIXTURE, manifest, "child-agent", tmp_path, tmp_path / "lineage.json")
    return tmp_path / "child-agent"


def test_evaluate_clone_skip_commands(tmp_path):
    clone = make_clone(tmp_path)
    result = evaluate_clone(clone, skip_commands=True, lineage_path=tmp_path / "lineage.json")
    assert result.readiness == "ready_with_warnings"
    assert (clone / ".agentmitosis" / "evaluation" / "latest.json").exists()


def test_evaluate_clone_passing_command(tmp_path):
    clone = make_clone(tmp_path)
    result = evaluate_clone(clone, commands=["python -c \"print('ok')\""], lineage_path=tmp_path / "lineage.json")
    assert result.readiness == "ready"


def test_evaluate_clone_failing_command(tmp_path):
    clone = make_clone(tmp_path)
    result = evaluate_clone(clone, commands=["python -c \"import sys; sys.exit(7)\""], lineage_path=tmp_path / "lineage.json")
    assert result.readiness == "failed"



def test_evaluate_marks_lineage_evaluating_before_commands(tmp_path, monkeypatch):
    from agentmitosis.io import read_json
    from agentmitosis.models import CommandResult
    import agentmitosis.evaluation as evaluation

    clone = make_clone(tmp_path)
    lineage_path = tmp_path / "lineage.json"
    observed = {}

    def fake_run_command(command, cwd, timeout):
        store = read_json(lineage_path)
        observed["status"] = store["entries"][0]["status"]
        observed["readiness"] = store["entries"][0]["evaluation_readiness"]
        return CommandResult(command, str(cwd), 0, 0.0, "", "", False)

    monkeypatch.setattr(evaluation, "run_command", fake_run_command)
    result = evaluation.evaluate_clone(clone, commands=["fake"], lineage_path=lineage_path)

    assert observed == {"status": "evaluating", "readiness": "evaluating"}
    assert result.readiness == "ready"
    assert read_json(lineage_path)["entries"][0]["evaluation_readiness"] == "ready"
