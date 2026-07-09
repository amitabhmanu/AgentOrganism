from agentorganism.assignments import create_assignment
from agentorganism.evaluation import evaluate_assignment
from agentorganism.governance import governance_path
from agentorganism.init import initialize
from agentorganism.jsonio import read_json, write_json
from agentorganism.paths import task_dir
from agentorganism.recovery import recover_assignment
from agentorganism.work_loop import WorkLoopResult


def broken_calculator(tmp_path):
    td=task_dir(tmp_path,"task-1")
    app=td/"outputs"/"assignment-math"/"developed_app"
    app.mkdir(parents=True)
    (app/"app.py").write_text("def add(a,b):\n    return a-b\n",encoding="utf-8")
    (app/"test_app.py").write_text("from app import add\n\ndef test_add():\n    assert add(1,2)==3\n",encoding="utf-8")
    assignment=create_assignment(tmp_path,"task-1","math-agent","math-developer",app)
    assignment.instructions="Build a calculator"
    output={"assignment_id":assignment.assignment_id,"agent_id":assignment.agent_id,"role":assignment.role,"warnings":[],"generated_workspace":str(app)}
    evaluation=evaluate_assignment(tmp_path,"task-1",assignment.assignment_id,output,"software-development")
    return assignment,output,evaluation


def test_failed_artifact_is_repaired_and_retested(tmp_path):
    initialize(tmp_path,force=True)
    assignment,output,evaluation=broken_calculator(tmp_path)
    repaired,final,attempts=recover_assignment(tmp_path,"task-1",assignment,output,evaluation,"software-development")
    assert final["status"]=="passed"
    assert repaired["recovery"]["status"]=="recovered"
    assert len(attempts)==1
    assert read_json(task_dir(tmp_path,"task-1")/"recovery"/assignment.assignment_id/"initial-evaluation.json")["status"]=="failed"
    assert read_json(task_dir(tmp_path,"task-1")/"evaluations"/f"{assignment.assignment_id}.json")["status"]=="passed"


def test_recovery_stops_at_governed_budget(tmp_path,monkeypatch):
    initialize(tmp_path,force=True)
    policy=read_json(governance_path(tmp_path))
    policy["recovery"]["max_repair_attempts"]=1
    write_json(governance_path(tmp_path),policy)
    assignment,output,evaluation=broken_calculator(tmp_path)
    monkeypatch.setattr("agentorganism.recovery.run_work_loop",lambda context: WorkLoopResult())
    repaired,final,attempts=recover_assignment(tmp_path,"task-1",assignment,output,evaluation,"software-development")
    assert final["status"]=="failed"
    assert repaired["recovery"]["status"]=="exhausted"
    assert len(attempts)==1


def test_recovery_rejects_generated_workspace_outside_task(tmp_path):
    initialize(tmp_path,force=True)
    assignment,output,evaluation=broken_calculator(tmp_path)
    output["generated_workspace"]=str(tmp_path/"outside")
    try:
        recover_assignment(tmp_path,"task-1",assignment,output,evaluation,"software-development")
    except Exception as exc:
        assert "outside" in str(exc)
    else:
        raise AssertionError("unsafe recovery workspace was accepted")
