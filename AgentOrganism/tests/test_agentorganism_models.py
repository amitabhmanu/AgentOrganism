from agentorganism.models import CapabilityContract

def test_capability_contract_round_trip():
    c=CapabilityContract("a1","documentation","desc",["repository_summarization"],["limit"],["workspace"],["report"],[],[],[],[],"ready",0.7,None)
    assert CapabilityContract.from_dict(c.to_dict()).to_dict()==c.to_dict()

def test_capability_contract_rejects_bad_confidence():
    try: CapabilityContract("a1","documentation","desc",["cap"],[],[],[],[],[],[],[],"ready",2.0)
    except ValueError as exc: assert "confidence" in str(exc)
    else: raise AssertionError("expected ValueError")
