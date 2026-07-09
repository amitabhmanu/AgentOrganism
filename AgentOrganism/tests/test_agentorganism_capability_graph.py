from agentorganism.capability_graph import resolve_goal
from agentorganism.init import initialize
from agentorganism.tasks import create_task, write_plan


def test_capability_graph_resolves_calculator_software_development_roles():
    resolution = resolve_goal("Build a calculator with divide-by-zero validation", "software-development")
    assert "use_case_analysis" in resolution.capabilities
    assert "python_implementation" in resolution.capabilities
    assert "math_implementation" in resolution.capabilities
    assert {"product", "developer", "math-developer", "testing", "security"}.issubset(set(resolution.roles))
    assert resolution.roles[:5] == ["product", "developer", "math-developer", "testing", "security"]
    assert resolution.capability_roles["math_implementation"] == ["math-developer"]


def test_task_plan_uses_capability_graph_for_roles(tmp_path):
    initialize(tmp_path, force=True)
    task = create_task(tmp_path, "Build a calculator", tmp_path, workflow_type="software-development")
    plan = write_plan(tmp_path, task.task_id, "software-development")
    assert "math-developer" in plan.required_roles
    assert "math_implementation" in plan.required_capabilities
