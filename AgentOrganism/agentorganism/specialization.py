from __future__ import annotations
from pathlib import Path
from uuid import uuid4
from .constants import SCHEMA_VERSION, STEM_AGENT_ID
from .errors import GovernanceError
from .governance import ensure_delegation_allowed, load_governance
from .jsonio import read_json, write_json
from .paths import organism_dir
from .registry import load_agents
from .timeutil import utc_now

def _store_path(workspace: Path) -> Path:
    return organism_dir(workspace)/"registry"/"specialization-requests.json"

def _load(workspace: Path) -> dict:
    path=_store_path(workspace)
    return read_json(path) if path.exists() else {"schema_version":SCHEMA_VERSION,"updated_at":utc_now(),"requests":[]}

def _save(workspace: Path, store: dict) -> None:
    store["updated_at"]=utc_now(); write_json(_store_path(workspace),store)

def submit_request(workspace: Path, task_id: str, requesting_agent_id: str, requested_role: str, reason: str, capabilities_needed: list[str]) -> dict:
    agents={a.agent_id:a for a in load_agents(workspace)}
    if requesting_agent_id not in agents: raise GovernanceError(f"Unknown requesting agent {requesting_agent_id}")
    parent=agents[requesting_agent_id]; policy=load_governance(workspace)
    ensure_delegation_allowed(policy,parent.role,requested_role)
    now=utc_now(); request={"schema_version":SCHEMA_VERSION,"request_id":f"spec-{uuid4().hex[:12]}","task_id":task_id,"requesting_agent_id":requesting_agent_id,"requesting_role":parent.role,"requested_role":requested_role,"reason":reason,"capabilities_needed":capabilities_needed,"parent_generation":parent.generation,"proposed_generation":parent.generation+1,"status":"requested","decision_reasons":[],"created_at":now,"updated_at":now,"created_agent_id":None}
    store=_load(workspace); store["requests"].append(request); _save(workspace,store); return request

def decide_request(workspace: Path, request_id: str) -> dict:
    store=_load(workspace); request=next(r for r in store["requests"] if r["request_id"]==request_id); policy=load_governance(workspace); clone_policy=policy.get("clone_creation",{})
    reasons=[]
    if request["proposed_generation"]>clone_policy.get("max_generation",2): reasons.append("maximum generation exceeded")
    if len(load_agents(workspace))>=clone_policy.get("max_agents",12): reasons.append("organism agent budget exhausted")
    task_approved=sum(1 for r in store["requests"] if r["task_id"]==request["task_id"] and r["status"] in {"approved","creating","created"})
    if task_approved>=clone_policy.get("max_specializations_per_task",3): reasons.append("task specialization budget exhausted")
    request["status"]="rejected" if reasons else "approved"; request["decision_reasons"]=reasons or ["delegation, generation, and budget policy passed"]; request["updated_at"]=utc_now(); _save(workspace,store); return request

def update_request(workspace: Path, request_id: str, status: str, created_agent_id: str|None=None, reason: str|None=None) -> dict:
    store=_load(workspace); request=next(r for r in store["requests"] if r["request_id"]==request_id); request["status"]=status; request["created_agent_id"]=created_agent_id or request.get("created_agent_id")
    if reason: request["decision_reasons"].append(reason)
    request["updated_at"]=utc_now(); _save(workspace,store); return request

def list_requests(workspace: Path) -> list[dict]:
    return _load(workspace)["requests"]
