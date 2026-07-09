from __future__ import annotations
from pathlib import Path
from .constants import SCHEMA_VERSION
from .jsonio import write_json
from .models import AssignmentRecord
from .paths import normalize_path, task_dir
from .timeutil import utc_now
SECRET_PATTERNS=[".env","secret","secrets",".pem",".key"]; UNSAFE_PATTERNS=["git reset --hard","rm -rf","format ","del "]
def create_assignment(workspace: Path, task_id: str, agent_id: str, role: str, target_workspace: Path):
    now=utc_now(); aid=f"assignment-{role}-{agent_id}"; out=task_dir(workspace,task_id)/"outputs"/aid
    rec=AssignmentRecord(SCHEMA_VERSION,aid,task_id,agent_id,role,"assigned",f"Run {role} review",[normalize_path(target_workspace)],normalize_path(out),now,now)
    write_json(task_dir(workspace,task_id)/"assignments"/f"{aid}.json",rec.to_dict()); return rec
def save_assignment(workspace: Path, a: AssignmentRecord): a.updated_at=utc_now(); write_json(task_dir(workspace,a.task_id)/"assignments"/f"{a.assignment_id}.json",a.to_dict())
def _walk_files(target: Path, limit=300):
    skip={".git",".venv","venv","__pycache__",".pytest_cache","node_modules",".agentorganism",".agentmitosis"}; files=[]
    for p in target.rglob("*"):
        rel_parts=p.relative_to(target).parts
        if any(part in skip for part in rel_parts): continue
        if p.is_file(): files.append(p)
        if len(files)>=limit: break
    return files
def execute_assignment(workspace: Path, assignment: AssignmentRecord, target_workspace: Path):
    from .custom_agents import run_custom_agent
    from .work_loop import WorkLoopContext

    assignment.status="running"
    save_assignment(workspace,assignment)
    out=Path(assignment.output_dir)
    out.mkdir(parents=True,exist_ok=True)
    files=_walk_files(target_workspace)
    context=WorkLoopContext(
        workspace=workspace,
        task_id=assignment.task_id,
        agent_id=assignment.agent_id,
        role=assignment.role,
        instructions=assignment.instructions,
        target_workspace=target_workspace,
        output_dir=out,
        files=files,
    )
    result,runtime_name=run_custom_agent(context)
    output={
        "schema_version":SCHEMA_VERSION,
        "assignment_id":assignment.assignment_id,
        "agent_id":assignment.agent_id,
        "role":assignment.role,
        "status":"completed",
        "findings":result.findings,
        "artifacts":result.artifacts,
        "warnings":result.warnings,
        "limitations":result.limitations,
        "specialization_requests":result.specialization_requests,
        "work_loop":"codex_custom_agent" if runtime_name.startswith("codex") else "bounded_artifact_work_loop",
        "agent_runtime":runtime_name,
        "generated_workspace":normalize_path(result.generated_workspace) if result.generated_workspace else None,
    }
    write_json(out/"output.json",output)
    md=[f"# {assignment.role.title()} Assignment","",f"Agent: {assignment.agent_id}","",f"Agent runtime: {runtime_name}",""]
    for finding in result.findings:
        md += [f"## {finding['title']}", finding["body"], ""]
    if result.specialization_requests:
        md += ["## Specialization Requests"] + [f"- {req['requested_role']}: {req['reason']}" for req in result.specialization_requests] + [""]
    if result.warnings:
        md += ["## Warnings"] + [f"- {warning}" for warning in result.warnings] + [""]
    (out/"output.md").write_text("\n".join(md),encoding="utf-8")
    assignment.status="completed"
    assignment.result_path=normalize_path(out/"output.json")
    save_assignment(workspace,assignment)
    return output
