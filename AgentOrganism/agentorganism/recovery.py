from __future__ import annotations

from pathlib import Path

from .assignments import _walk_files
from .evaluation import evaluate_assignment
from .governance import load_governance
from .jsonio import write_json
from .paths import ensure_under, normalize_path, task_dir
from .timeutil import utc_now
from .work_loop import WorkLoopContext, run_work_loop


def recover_assignment(
    workspace: Path,
    task_id: str,
    assignment,
    output: dict,
    evaluation: dict,
    workflow_type: str,
) -> tuple[dict, dict, list[dict]]:
    policy=load_governance(workspace).get("recovery",{})
    if (
        evaluation.get("status")!="failed"
        or not policy.get("enabled",True)
        or workflow_type not in policy.get("repairable_workflows",[])
        or assignment.role not in policy.get("repair_roles",[])
        or not output.get("generated_workspace")
    ):
        return output,evaluation,[]

    td=task_dir(workspace,task_id)
    generated=ensure_under(Path(output["generated_workspace"]),td)
    recovery_dir=td/"recovery"/assignment.assignment_id
    recovery_dir.mkdir(parents=True,exist_ok=True)
    write_json(recovery_dir/"initial-evaluation.json",evaluation)
    attempts=[]
    current=evaluation
    for number in range(1,int(policy.get("max_repair_attempts",1))+1):
        started=utc_now()
        context=WorkLoopContext(
            workspace=workspace,
            task_id=task_id,
            agent_id=assignment.agent_id,
            role=assignment.role,
            instructions=assignment.instructions,
            target_workspace=generated,
            output_dir=Path(assignment.output_dir),
            files=_walk_files(generated),
        )
        repaired=run_work_loop(context)
        if repaired.generated_workspace:
            output["generated_workspace"]=normalize_path(ensure_under(repaired.generated_workspace,td))
        current=evaluate_assignment(
            workspace,task_id,assignment.assignment_id,output,workflow_type,
            artifact_name=f"{assignment.assignment_id}.repair-{number:02d}",
        )
        attempt={
            "attempt":number,
            "agent_id":assignment.agent_id,
            "role":assignment.role,
            "started_at":started,
            "completed_at":utc_now(),
            "diagnosis":"Generated artifact tests failed; reran the bounded role work loop.",
            "generated_workspace":output["generated_workspace"],
            "status":"recovered" if current["status"]!="failed" else "failed",
            "evaluation_path":normalize_path(td/"evaluations"/f"{assignment.assignment_id}.repair-{number:02d}.json"),
        }
        attempts.append(attempt)
        write_json(recovery_dir/f"attempt-{number:02d}.json",attempt)
        if current["status"]!="failed":
            break
    write_json(td/"evaluations"/f"{assignment.assignment_id}.json",current)
    output["recovery"]={
        "attempts":attempts,
        "status":"recovered" if current["status"]!="failed" else "exhausted",
    }
    return output,current,attempts
