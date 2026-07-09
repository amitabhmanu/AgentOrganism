from agentorganism.init import initialize
from agentorganism.models import AgentRecord, EvaluationRef, LineageRef
from agentorganism.registry import add_agent, load_agents, routable_agents, update_health
from agentorganism.roles import make_contract
from agentorganism.timeutil import utc_now

def make_agent(agent_id="documentation-agent-01", role="documentation", health="ready"):
    now=utc_now(); return AgentRecord(agent_id,role,"agents/a",1,"stem-agent",make_contract(agent_id,role),health,0.0,now,now,EvaluationRef("ready",["ok"],now),LineageRef(agent_id,"stem-agent",1))

def test_registry_add_query_and_duplicate(tmp_path):
    initialize(tmp_path,force=True); add_agent(tmp_path,make_agent()); assert len(load_agents(tmp_path))==1
    try: add_agent(tmp_path,make_agent())
    except Exception as exc: assert "Duplicate" in str(exc)
    else: raise AssertionError("expected duplicate failure")

def test_non_routable_health_skipped(tmp_path):
    initialize(tmp_path,force=True); add_agent(tmp_path,make_agent()); update_health(tmp_path,"documentation-agent-01","quarantined")
    assert routable_agents(tmp_path)==[]
