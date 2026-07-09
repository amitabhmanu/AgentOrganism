import pytest
from agentorganism.differentiation import differentiate
from agentorganism.errors import GovernanceError
from agentorganism.init import initialize
from agentorganism.mitosis_adapter import FakeMitosisAdapter
from agentorganism.specialization import decide_request, list_requests, submit_request, update_request

def test_specialization_request_lifecycle_and_lineage(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready")
    parent=differentiate(tmp_path,adapter,"developer")
    request=submit_request(tmp_path,"task-1",parent.agent_id,"math-developer","Arithmetic needed",["math_implementation"])
    assert decide_request(tmp_path,request["request_id"])["status"]=="approved"
    child=differentiate(tmp_path,adapter,"math-developer",parent_agent_id=parent.agent_id,generation=2)
    update_request(tmp_path,request["request_id"],"created",child.agent_id)
    assert child.parent_agent_id==parent.agent_id
    assert child.generation==2
    assert list_requests(tmp_path)[0]["created_agent_id"]==child.agent_id

def test_disallowed_delegation_is_rejected(tmp_path):
    initialize(tmp_path,force=True); parent=differentiate(tmp_path,FakeMitosisAdapter("ready"),"documentation")
    with pytest.raises(GovernanceError):
        submit_request(tmp_path,"task-1",parent.agent_id,"math-developer","Not permitted",[])

def test_generation_limit_rejects_request(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready")
    parent=differentiate(tmp_path,adapter,"developer",generation=2)
    request=submit_request(tmp_path,"task-1",parent.agent_id,"math-developer","Too deep",[])
    decision=decide_request(tmp_path,request["request_id"])
    assert decision["status"]=="rejected"
    assert "maximum generation exceeded" in decision["decision_reasons"]
