from __future__ import annotations
from pathlib import Path
from .constants import STEM_AGENT_ID
from .governance import accepted_readiness, ensure_can_differentiate, load_governance
from .models import AgentRecord, EvaluationRef, LineageRef
from .registry import add_agent, load_agents
from .roles import make_contract
from .timeutil import utc_now

def next_agent_name(workspace: Path, role: str):
    used={a.agent_id for a in load_agents(workspace) if a.role==role}
    external=workspace.resolve().parent/"AgentOrganism-agents"
    if external.exists():
        used.update(p.name for p in external.iterdir() if p.is_dir() and p.name.startswith(f"{role}-agent-"))
    index=1
    while True:
        candidate=f"{role}-agent-{index:02d}"
        if candidate not in used:
            return candidate
        index += 1
def differentiate(workspace: Path, adapter, role: str, name: str|None=None, source: Path|None=None, accept_warnings=False, parent_agent_id=STEM_AGENT_ID, generation=1):
    policy=load_governance(workspace); ensure_can_differentiate(policy, STEM_AGENT_ID)
    if generation>policy.get("clone_creation",{}).get("max_generation",2): raise RuntimeError("Maximum agent generation exceeded")
    if len(load_agents(workspace))>=policy.get("clone_creation",{}).get("max_agents",12): raise RuntimeError("Organism agent budget exhausted")
    agent_id=name or next_agent_name(workspace,role); source=source or workspace
    clone=adapter.clone(source,agent_id,role); ev=adapter.evaluate(Path(clone.clone_workspace))
    if ev.readiness not in accepted_readiness(policy, accept_warnings): raise RuntimeError(f"Clone readiness {ev.readiness} is not accepted")
    now=utc_now(); contract=make_contract(agent_id,role,ev.readiness,clone.lineage_path)
    record=AgentRecord(agent_id,role,clone.clone_workspace,generation,parent_agent_id,contract,"ready",0.0,now,now,EvaluationRef(ev.readiness,ev.evidence,now,ev.evaluation_path),LineageRef(clone.clone_id,parent_agent_id,generation,clone.lineage_path))
    add_agent(workspace,record); return record
