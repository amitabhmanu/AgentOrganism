from agentorganism.evaluation import evaluate_assignment
from agentorganism.init import initialize
from agentorganism.jsonio import read_json
from agentorganism.memory import update_memory
from agentorganism.paths import organism_dir, task_dir

def test_software_artifact_evaluation_passes_generated_tests(tmp_path):
    initialize(tmp_path,force=True)
    app=tmp_path/"app"
    app.mkdir()
    (app/"app.py").write_text("def add(a,b):\n    return a+b\n",encoding="utf-8")
    (app/"test_app.py").write_text("from app import add\n\ndef test_add():\n    assert add(1,2)==3\n",encoding="utf-8")
    output={"assignment_id":"assignment-dev","agent_id":"developer-agent-01","warnings":[],"generated_workspace":str(app)}
    result=evaluate_assignment(tmp_path,"task-1","assignment-dev",output,"software-development")
    assert result["status"]=="passed"
    assert any(check["name"]=="software_artifact_tests" and check["status"]=="passed" for check in result["checks"])
    assert (task_dir(tmp_path,"task-1")/"evaluations"/"assignment-dev.json").exists()

def test_software_artifact_evaluation_fails_broken_generated_tests(tmp_path):
    initialize(tmp_path,force=True)
    app=tmp_path/"broken-app"
    app.mkdir()
    (app/"app.py").write_text("def add(a,b):\n    return a-b\n",encoding="utf-8")
    (app/"test_app.py").write_text("from app import add\n\ndef test_add():\n    assert add(1,2)==3\n",encoding="utf-8")
    output={"assignment_id":"assignment-dev","agent_id":"developer-agent-01","warnings":[],"generated_workspace":str(app)}
    result=evaluate_assignment(tmp_path,"task-1","assignment-dev",output,"software-development")
    assert result["status"]=="failed"
    assert "Generated software artifact tests failed" in result["warnings"]

def test_memory_counts_failed_evaluations(tmp_path):
    initialize(tmp_path,force=True)
    update_memory(
        tmp_path,
        [{"assignment_id":"assignment-dev","agent_id":"developer-agent-01","warnings":["Generated software artifact tests failed"]}],
        {"task_id":"task-1","selected_agents":["developer-agent-01"],"missing_capabilities":[]},
        [{"subject_id":"assignment-dev","status":"failed"}],
    )
    perf=read_json(organism_dir(tmp_path)/"memory"/"performance.json")
    assert perf["agents"]["developer-agent-01"]["assignments_failed"]==1
