from agentorganism.differentiation import differentiate
from agentorganism.init import initialize
from agentorganism.mitosis_adapter import FakeMitosisAdapter
from agentorganism.registry import load_agents

def test_differentiate_registers_ready_agent(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready"); record=differentiate(tmp_path,adapter,"documentation")
    assert record.agent_id=="documentation-agent-01" and load_agents(tmp_path)[0].lineage.lineage_path

def test_failed_differentiation_does_not_register(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("failed")
    try: differentiate(tmp_path,adapter,"documentation")
    except RuntimeError: pass
    else: raise AssertionError("expected failure")
    assert load_agents(tmp_path)==[]
