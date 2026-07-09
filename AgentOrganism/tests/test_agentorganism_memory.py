from agentorganism.init import initialize
from agentorganism.jsonio import read_json, write_json
from agentorganism.memory import agent_memory_score, remembered_gap_notes, update_memory
from agentorganism.paths import organism_dir
from agentorganism.tasks import create_task, write_plan

def test_memory_scores_agent_history(tmp_path):
    initialize(tmp_path,force=True)
    write_json(organism_dir(tmp_path)/"memory"/"performance.json",{"schema_version":"0.1","agents":{"agent-a":{"assignments_completed":3,"assignments_failed":1,"warnings_emitted":4}}})
    assert agent_memory_score(tmp_path,"agent-a")==0.0

def test_update_memory_records_routing_history_and_gap_counts(tmp_path):
    initialize(tmp_path,force=True)
    update_memory(tmp_path,[{"agent_id":"agent-a","warnings":["missing tests"]}],{"task_id":"task-1","selected_agents":["agent-a"],"missing_capabilities":["unit_test_generation"]})
    update_memory(tmp_path,[],{"task_id":"task-2","selected_agents":[],"missing_capabilities":["unit_test_generation"]})
    gaps=read_json(organism_dir(tmp_path)/"memory"/"capability-gaps.json")
    history=read_json(organism_dir(tmp_path)/"memory"/"routing-history.json")
    assert gaps["gaps"][0]["count"]==2
    assert gaps["gaps"][0]["last_seen_task_id"]=="task-2"
    assert [d["task_id"] for d in history["decisions"]]==["task-1","task-2"]

def test_plan_includes_remembered_gap_notes(tmp_path):
    initialize(tmp_path,force=True)
    write_json(organism_dir(tmp_path)/"memory"/"capability-gaps.json",{"schema_version":"0.1","gaps":[{"capability":"test_discovery","count":2,"last_seen_task_id":"task-old"}]})
    task=create_task(tmp_path,"Run quality review",tmp_path,workflow_type="quality-review")
    plan=write_plan(tmp_path,task.task_id,"quality-review")
    assert remembered_gap_notes(tmp_path,["test_discovery"])==["memory: capability test_discovery has been missing 2 time(s)"]
    assert "memory: capability test_discovery has been missing 2 time(s)" in plan.evaluation_criteria
