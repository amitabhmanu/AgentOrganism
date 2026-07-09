from __future__ import annotations
from pathlib import Path
from .jsonio import read_json, write_json
from .paths import organism_dir
from .timeutil import utc_now

def memory_dir(workspace: Path) -> Path:
    return organism_dir(workspace)/"memory"

def _read_or_default(path: Path, default: dict) -> dict:
    return read_json(path) if path.exists() else default

def load_performance(workspace: Path) -> dict:
    return _read_or_default(memory_dir(workspace)/"performance.json", {"schema_version":"0.1","agents":{}})

def load_capability_gaps(workspace: Path) -> dict:
    return _read_or_default(memory_dir(workspace)/"capability-gaps.json", {"schema_version":"0.1","gaps":[]})

def load_routing_history(workspace: Path) -> dict:
    return _read_or_default(memory_dir(workspace)/"routing-history.json", {"schema_version":"0.1","decisions":[]})

def agent_memory_score(workspace: Path, agent_id: str) -> float:
    agent=load_performance(workspace).get("agents",{}).get(agent_id,{})
    completed=agent.get("assignments_completed",0)
    failed=agent.get("assignments_failed",0)
    warnings=agent.get("warnings_emitted",0)
    return completed - (failed * 2.0) - (warnings * 0.25)

def remembered_gap_notes(workspace: Path, capabilities: list[str]) -> list[str]:
    gaps=load_capability_gaps(workspace).get("gaps",[])
    notes=[]
    for cap in capabilities:
        gap=next((g for g in gaps if g.get("capability")==cap),None)
        if gap:
            notes.append(f"memory: capability {cap} has been missing {gap.get('count',0)} time(s)")
    return notes

def update_memory(workspace: Path, outputs: list[dict], routing: dict, evaluations: list[dict]|None=None):
    mem=memory_dir(workspace); perf_path=mem/"performance.json"; perf=load_performance(workspace)
    eval_by_assignment={e.get("subject_id"):e for e in evaluations or []}
    for o in outputs:
        a=perf.setdefault("agents",{}).setdefault(o["agent_id"],{"assignments_completed":0,"assignments_failed":0,"warnings_emitted":0}); a["assignments_completed"]+=1; a["warnings_emitted"]+=len(o.get("warnings",[]))
        if eval_by_assignment.get(o.get("assignment_id"),{}).get("status")=="failed":
            a["assignments_failed"]+=1
    perf["updated_at"]=utc_now(); write_json(perf_path,perf)
    gaps_path=mem/"capability-gaps.json"; gaps=load_capability_gaps(workspace)
    for cap in routing.get("missing_capabilities",[]):
        found=next((g for g in gaps["gaps"] if g["capability"]==cap),None)
        if found:
            found["count"]+=1; found["last_seen_task_id"]=routing.get("task_id")
        else: gaps["gaps"].append({"capability":cap,"count":1,"last_seen_task_id":routing.get("task_id")})
    gaps["updated_at"]=utc_now(); write_json(gaps_path,gaps)
    history=load_routing_history(workspace)
    history.setdefault("decisions",[]).append({"task_id":routing.get("task_id"),"selected_agents":routing.get("selected_agents",[]),"missing_capabilities":routing.get("missing_capabilities",[]),"created_at":utc_now()})
    history["updated_at"]=utc_now(); write_json(mem/"routing-history.json",history)
