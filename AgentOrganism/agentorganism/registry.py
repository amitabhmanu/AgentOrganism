from __future__ import annotations
from pathlib import Path
from .constants import SCHEMA_VERSION, NON_ROUTABLE_HEALTH
from .errors import ValidationError
from .jsonio import read_json, write_json
from .models import AgentRecord
from .paths import organism_dir
from .timeutil import utc_now

def registry_path(workspace: Path): return organism_dir(workspace)/"registry"/"agents.json"
def empty_registry(): return {"schema_version":SCHEMA_VERSION,"updated_at":utc_now(),"agents":[]}
def init_registry(workspace: Path): return write_json(registry_path(workspace), empty_registry())
def load_agents(workspace: Path):
    p=registry_path(workspace)
    return [] if not p.exists() else [AgentRecord.from_dict(x) for x in read_json(p).get("agents",[])]
def save_agents(workspace: Path, agents: list[AgentRecord]): return write_json(registry_path(workspace), {"schema_version":SCHEMA_VERSION,"updated_at":utc_now(),"agents":[a.to_dict() for a in agents]})
def add_agent(workspace: Path, agent: AgentRecord):
    agents=load_agents(workspace)
    if any(a.agent_id==agent.agent_id for a in agents): raise ValidationError(f"Duplicate agent_id {agent.agent_id}")
    agents.append(agent); save_agents(workspace, agents)
def get_agent(workspace: Path, agent_id: str): return next((a for a in load_agents(workspace) if a.agent_id==agent_id), None)
def update_agent(workspace: Path, updated: AgentRecord):
    agents=load_agents(workspace)
    for i,a in enumerate(agents):
        if a.agent_id==updated.agent_id: agents[i]=updated; save_agents(workspace,agents); return
    raise ValidationError(f"Unknown agent {updated.agent_id}")
def update_health(workspace: Path, agent_id: str, health: str, load: float|None=None, failure_increment=False):
    a=get_agent(workspace,agent_id)
    if not a: raise ValidationError(f"Unknown agent {agent_id}")
    a.health=health; a.updated_at=utc_now()
    if load is not None: a.load=load
    if failure_increment: a.failure_count+=1
    update_agent(workspace,a); return a
def routable_agents(workspace: Path): return [a for a in load_agents(workspace) if a.health not in NON_ROUTABLE_HEALTH and a.contract.readiness!="failed"]
