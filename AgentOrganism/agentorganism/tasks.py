from __future__ import annotations
from pathlib import Path
from .constants import SCHEMA_VERSION
from .jsonio import read_json, write_json
from .models import TaskPlan, TaskRecord, WorkflowStep
from .organs import ORGANS
from .paths import normalize_path, task_dir
from .capability_graph import infer_capabilities, resolve_goal
from .memory import remembered_gap_notes
from .timeutil import utc_now

def next_task_id(workspace: Path):
    base=task_dir(workspace,"x").parent; base.mkdir(parents=True,exist_ok=True); count=len([p for p in base.iterdir() if p.is_dir() and p.name.startswith("task-")])+1
    return f"task-{utc_now().replace('-','').replace(':','').replace('Z','')[:15]}-{count:06d}"
def create_task(workspace: Path, request: str, target_workspace: Path|None=None, risk="medium", workflow_type: str|None=None):
    tid=next_task_id(workspace); now=utc_now(); caps=infer_capabilities(request,workflow_type); target=target_workspace or workspace
    task=TaskRecord(SCHEMA_VERSION,tid,request,normalize_path(target),"submitted",now,now,caps,risk); write_json(task_dir(workspace,tid)/"task.json",task.to_dict()); return task
def load_task(workspace: Path, task_id: str): return TaskRecord.from_dict(read_json(task_dir(workspace,task_id)/"task.json"))
def save_task(workspace: Path, task: TaskRecord): task.updated_at=utc_now(); write_json(task_dir(workspace,task.task_id)/"task.json",task.to_dict())
def build_plan(task: TaskRecord, workflow_type: str|None=None, workspace: Path|None=None):
    wf=workflow_type or ("quality-review" if "quality" in task.user_request.lower() or "review" in task.user_request.lower() else "ad-hoc")
    resolution=resolve_goal(task.user_request, wf if wf in ORGANS else None)
    caps=resolution.capabilities
    roles=resolution.roles
    strategy=ORGANS.get(wf, {}).get("integration_strategy", "role_grouped_report")
    steps=[WorkflowStep(f"{r}-task",r,[]) for r in roles]
    criteria=["capability graph roles produced outputs"]
    if workspace is not None:
        criteria.extend(remembered_gap_notes(workspace,caps))
    return TaskPlan(SCHEMA_VERSION,task.task_id,wf,roles,caps,steps,criteria,strategy)
def write_plan(workspace: Path, task_id: str, workflow_type: str|None=None):
    task=load_task(workspace,task_id); plan=build_plan(task,workflow_type,workspace); td=task_dir(workspace,task_id); write_json(td/"plan.json",plan.to_dict()); task.status="planned"; task.plan_path=normalize_path(td/"plan.json"); task.required_capabilities=plan.required_capabilities; save_task(workspace,task); return plan
def load_plan(workspace: Path, task_id: str): return TaskPlan.from_dict(read_json(task_dir(workspace,task_id)/"plan.json"))
