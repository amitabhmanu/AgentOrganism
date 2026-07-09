from pathlib import Path

from agentorganism.init import initialize
from agentorganism.jsonio import read_json
from agentorganism.mitosis_adapter import FakeMitosisAdapter
from agentorganism.registry import load_agents
from agentorganism.tasks import create_task, write_plan
from agentorganism.workflow import run_task
from agentorganism.paths import task_dir


def test_software_development_organ_creates_specialists_and_working_app(tmp_path):
    initialize(tmp_path, force=True)
    adapter = FakeMitosisAdapter("ready")
    task = create_task(tmp_path, "Build a calculator with add, subtract, multiply, and divide", tmp_path, workflow_type="software-development")
    write_plan(tmp_path, task.task_id, "software-development")

    summary = run_task(tmp_path, task.task_id, adapter=adapter, allow_differentiate=True)

    roles = {agent.role for agent in load_agents(tmp_path)}
    assert {"product", "developer", "math-developer", "testing", "security"}.issubset(roles)
    task_data = read_json(task_dir(tmp_path, task.task_id) / "task.json")
    assert task_data["readiness"] == "ready"
    summary_text = Path(summary).read_text(encoding="utf-8")
    assert "Super-specialist requested" in summary_text
    assert "Calculator module implemented by math-developer" in summary_text
    assert "Pytest execution" in summary_text
    task_root = task_dir(tmp_path, task.task_id)
    math_output = read_json(task_root / "outputs" / "assignment-math-developer-math-developer-agent-01" / "output.json")
    assert math_output["work_loop"] == "bounded_artifact_work_loop"
    assert math_output["generated_workspace"]
    math_eval = read_json(task_root / "evaluations" / "assignment-math-developer-math-developer-agent-01.json")
    assert any(check["name"] == "software_artifact_tests" and check["status"] == "passed" for check in math_eval["checks"])


def test_software_development_organ_can_build_palindrome_use_case(tmp_path):
    initialize(tmp_path, force=True)
    adapter = FakeMitosisAdapter("ready")
    task = create_task(tmp_path, "Build a palindrome checker", tmp_path, workflow_type="software-development")
    write_plan(tmp_path, task.task_id, "software-development")

    summary = run_task(tmp_path, task.task_id, adapter=adapter, allow_differentiate=True)

    assert "Palindrome utility implemented" in Path(summary).read_text(encoding="utf-8")
    assert read_json(task_dir(tmp_path, task.task_id) / "task.json")["readiness"] == "ready"
