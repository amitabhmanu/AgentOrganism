from agentorganism.differentiation import differentiate
from agentorganism.init import initialize
from agentorganism.jsonio import read_json
from agentorganism.mitosis_adapter import FakeMitosisAdapter
from agentorganism.paths import task_dir
from agentorganism.tasks import create_task, write_plan
from agentorganism.workflow import run_task

def setup(tmp_path):
    initialize(tmp_path,force=True); adapter=FakeMitosisAdapter("ready")
    for role in ["documentation","testing","security"]: differentiate(tmp_path,adapter,role)
    return adapter

def test_quality_review_workflow(tmp_path):
    (tmp_path/"README.md").write_text("# Demo\n",encoding="utf-8"); (tmp_path/"pkg.py").write_text("def add(a,b): return a+b\n",encoding="utf-8"); (tmp_path/"test_pkg.py").write_text("def test_add(): assert 1 + 1 == 2\n",encoding="utf-8")
    adapter=setup(tmp_path); task=create_task(tmp_path,"Run quality review",tmp_path,workflow_type="quality-review"); write_plan(tmp_path,task.task_id,"quality-review"); summary=run_task(tmp_path,task.task_id,adapter=adapter)
    assert "integration-summary.md" in summary and (task_dir(tmp_path,task.task_id)/"routing.json").exists()
    assert "Documentation" in (task_dir(tmp_path,task.task_id)/"integration-summary.md").read_text(encoding="utf-8")

def test_no_tests_project_records_warning(tmp_path):
    (tmp_path/"README.md").write_text("# Demo\n",encoding="utf-8"); (tmp_path/"pkg.py").write_text("def add(a,b): return a+b\n",encoding="utf-8")
    adapter=setup(tmp_path); task=create_task(tmp_path,"Run quality review",tmp_path,workflow_type="quality-review"); write_plan(tmp_path,task.task_id,"quality-review"); run_task(tmp_path,task.task_id,adapter=adapter)
    assert read_json(task_dir(tmp_path,task.task_id)/"task.json")["readiness"]=="ready_with_warnings"
