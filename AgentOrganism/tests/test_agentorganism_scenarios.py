from pathlib import Path
from agentorganism.differentiation import differentiate
from agentorganism.init import initialize
from agentorganism.mitosis_adapter import FakeMitosisAdapter
from agentorganism.registry import load_agents, update_health
from agentorganism.routing import route
from agentorganism.tasks import create_task, write_plan
from agentorganism.timeutil import utc_now
from agentorganism.workflow import run_task

def setup_agents(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready")
    for role in ["documentation","testing","security"]: differentiate(tmp_path,adapter,role)
    return adapter

def test_security_warning_scenario(tmp_path):
    (tmp_path/".env.secret").write_text("TOKEN=x\n",encoding="utf-8"); adapter=setup_agents(tmp_path); task=create_task(tmp_path,"Run quality review",tmp_path,workflow_type="quality-review"); write_plan(tmp_path,task.task_id,"quality-review"); summary=run_task(tmp_path,task.task_id,adapter=adapter)
    assert "Warnings" in Path(summary).read_text(encoding="utf-8")

def test_quarantined_agent_not_routed(tmp_path):
    setup_agents(tmp_path); update_health(tmp_path,"testing-agent-01","quarantined"); decision=route(tmp_path,"task-x",["test_discovery"],utc_now(),["testing"])
    assert decision.selected_agents==[] and "role:testing" in decision.missing_capabilities

def test_missing_agent_differentiates_when_allowed(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready"); task=create_task(tmp_path,"Run quality review",tmp_path,workflow_type="quality-review"); write_plan(tmp_path,task.task_id,"quality-review"); run_task(tmp_path,task.task_id,adapter=adapter,allow_differentiate=True)
    assert {a.role for a in load_agents(tmp_path)}=={"documentation","testing","security"}
