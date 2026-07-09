from agentorganism.init import initialize
from agentorganism.jsonio import write_json
from agentorganism.models import AgentRecord
from agentorganism.paths import organism_dir
from agentorganism.registry import add_agent, update_health
from agentorganism.roles import make_contract
from agentorganism.routing import infer_capabilities, route
from agentorganism.timeutil import utc_now

def agent(agent_id, role):
    now=utc_now(); return AgentRecord(agent_id,role,"agents/x",1,"stem-agent",make_contract(agent_id,role),"ready",0.0,now,now)

def test_infer_testing_capabilities(): assert "test_execution" in infer_capabilities("add regression pytest coverage")

def test_route_skips_quarantined_agent(tmp_path):
    initialize(tmp_path,force=True); add_agent(tmp_path,agent("testing-agent-01","testing")); update_health(tmp_path,"testing-agent-01","quarantined")
    decision=route(tmp_path,"t1",["test_discovery"],utc_now(),["testing"])
    assert decision.selected_agents==[] and "role:testing" in decision.missing_capabilities

def test_route_prefers_agent_with_better_memory_score(tmp_path):
    initialize(tmp_path,force=True)
    add_agent(tmp_path,agent("testing-agent-01","testing"))
    add_agent(tmp_path,agent("testing-agent-02","testing"))
    write_json(organism_dir(tmp_path)/"memory"/"performance.json",{"schema_version":"0.1","agents":{"testing-agent-01":{"assignments_completed":1,"assignments_failed":0,"warnings_emitted":8},"testing-agent-02":{"assignments_completed":4,"assignments_failed":0,"warnings_emitted":0}}})
    decision=route(tmp_path,"t1",["test_discovery"],utc_now(),["testing"])
    assert decision.selected_agents==["testing-agent-02"]
    assert any("memory score" in item for item in decision.rationale)
