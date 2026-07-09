import pytest

from agentorganism.custom_agents import FakeCodexRuntime, make_profile, run_custom_agent,runtime_smoke_test,runtime_status
from agentorganism.errors import AgentOrganismError
from agentorganism.governance import governance_path
from agentorganism.init import initialize
from agentorganism.jsonio import read_json,write_json
from agentorganism.paths import organism_dir,task_dir
from agentorganism.work_loop import WorkLoopContext


def context(tmp_path,role="documentation"):
    output=task_dir(tmp_path,"task-1")/"outputs"/"assignment-1"
    output.mkdir(parents=True,exist_ok=True)
    return WorkLoopContext(tmp_path,"task-1","agent-1",role,"Review this project",tmp_path,output,[])


def enable_codex(tmp_path):
    policy=read_json(governance_path(tmp_path))
    policy["agent_runtime"]["backend"]="codex"
    write_json(governance_path(tmp_path),policy)


def valid_result(**changes):
    result={"findings":[],"warnings":[],"limitations":[],"artifacts":["output.md"],"specialization_requests":[],"generated_workspace":None}
    result.update(changes)
    return result


def test_init_writes_role_specific_codex_profiles(tmp_path):
    initialize(tmp_path,force=True)
    profile=read_json(organism_dir(tmp_path)/"agents"/"profiles"/"developer.json")
    assert profile["role"]=="developer"
    assert profile["sandbox"]=="workspace-write"
    assert "write_task_artifacts" in profile["tools"]
    assert make_profile("security").sandbox=="read-only"
    assert profile["output_schema"]["properties"]["findings"]["items"]["additionalProperties"] is False


def test_codex_runtime_returns_validated_structured_result(tmp_path):
    initialize(tmp_path,force=True)
    enable_codex(tmp_path)
    runtime=FakeCodexRuntime(valid_result(findings=[{"severity":"info","title":"Reviewed","body":"Done","evidence":[]}]))
    result,name=run_custom_agent(context(tmp_path),runtime)
    assert name=="codex-fake"
    assert result.findings[0]["title"]=="Reviewed"
    assert runtime.calls[0][1].role=="documentation"


def test_codex_runtime_rejects_invalid_result(tmp_path):
    initialize(tmp_path,force=True)
    enable_codex(tmp_path)
    with pytest.raises(AgentOrganismError,match="missing fields"):
        run_custom_agent(context(tmp_path),FakeCodexRuntime({"findings":[]}))


def test_codex_runtime_rejects_generated_workspace_outside_assignment(tmp_path):
    initialize(tmp_path,force=True)
    enable_codex(tmp_path)
    result=valid_result(generated_workspace=str(tmp_path/"source-repository"))
    with pytest.raises(Exception,match="outside"):
        run_custom_agent(context(tmp_path,"developer"),FakeCodexRuntime(result))


def test_codex_failure_does_not_silently_fallback(tmp_path):
    initialize(tmp_path,force=True)
    enable_codex(tmp_path)
    class FailedRuntime:
        name="failed"
        def run(self,ctx,profile): raise AgentOrganismError("Codex unavailable")
    with pytest.raises(AgentOrganismError,match="unavailable"):
        run_custom_agent(context(tmp_path),FailedRuntime())


def test_runtime_status_reports_configuration_and_probe(tmp_path):
    initialize(tmp_path,force=True)
    class Runtime:
        def probe(self): return {"available":True,"version":"codex-test"}
    status=runtime_status(tmp_path,Runtime())
    assert status["configured_backend"]=="deterministic"
    assert status["configured_executable"]=="codex"
    assert status["codex"]["version"]=="codex-test"


def test_runtime_smoke_test_uses_isolated_task_context(tmp_path):
    initialize(tmp_path,force=True)
    enable_codex(tmp_path)
    runtime=FakeCodexRuntime(valid_result(findings=[{"severity":"info","title":"Runtime ready","body":"Confirmed","evidence":[]}]))
    result=runtime_smoke_test(tmp_path,runtime)
    assert result["status"]=="passed"
    ctx=runtime.calls[0][0]
    assert ctx.files==[]
    assert "runtime-smoke-test" in str(ctx.target_workspace)
