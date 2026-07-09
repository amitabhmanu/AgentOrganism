from __future__ import annotations
import sys
from pathlib import Path
from .constants import SCHEMA_VERSION
from .execution import run_governed_command
from .jsonio import write_json
from .paths import normalize_path, task_dir
from .timeutil import utc_now

def _software_artifact_check(output: dict) -> tuple[list[dict], list[str], list[str]]:
    generated=output.get("generated_workspace")
    if not generated:
        return [], [], []
    path=Path(generated).resolve()
    tests=[p for p in path.glob("test_*.py") if p.is_file()]
    if not tests:
        return [{"name":"software_artifact_tests","status":"warning","details":"generated workspace has no pytest tests"}], ["Generated software artifact has no tests"], [normalize_path(path)]
    try:
        completed=run_governed_command(workspace=Path(output.get("organism_workspace",".")).resolve() if output.get("organism_workspace") else path,args=[sys.executable,"-m","pytest","-q"],cwd=path)
    except Exception as exc:
        return [{"name":"software_artifact_tests","status":"failed","details":str(exc)}], [f"Generated software artifact check could not run: {exc}"], [normalize_path(path)]
    details=f"pytest exit code {completed['exit_code']}"
    check_status=completed["status"]
    warnings=[] if check_status=="passed" else ["Generated software artifact tests failed"]
    return [{"name":"software_artifact_tests","status":check_status,"details":details,"stdout":completed["stdout"],"stderr":completed["stderr"],"execution":completed}], warnings, [normalize_path(path)]

def evaluate_assignment(workspace: Path, task_id: str, assignment_id: str, output: dict, workflow_type: str|None=None, artifact_name: str|None=None):
    now=utc_now(); warnings=list(output.get("warnings",[])); checks=[{"name":"output_exists","status":"passed","details":"assignment output generated"}]; evidence=[output.get("assignment_id",assignment_id)]
    if workflow_type=="software-development":
        output=dict(output); output["organism_workspace"]=str(workspace)
        artifact_checks, artifact_warnings, artifact_evidence=_software_artifact_check(output)
        checks.extend(artifact_checks); warnings.extend(artifact_warnings); evidence.extend(artifact_evidence)
    status="failed" if any(c.get("status")=="failed" for c in checks) else ("passed_with_warnings" if warnings else "passed")
    result={"schema_version":SCHEMA_VERSION,"subject_id":assignment_id,"subject_type":"assignment","status":status,"started_at":now,"completed_at":now,"checks":checks,"warnings":warnings,"evidence":evidence}
    name=artifact_name or assignment_id
    write_json(task_dir(workspace,task_id)/"evaluations"/f"{name}.json",result); return result
def workflow_readiness(evaluations: list[dict]):
    if any(e.get("status")=="failed" for e in evaluations): return "failed"
    if any(e.get("warnings") for e in evaluations): return "ready_with_warnings"
    return "ready"
