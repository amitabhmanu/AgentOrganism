from __future__ import annotations
from dataclasses import asdict, dataclass
from pathlib import Path
from .registry import load_agents
from .capability_graph import infer_capabilities
from .memory import agent_memory_score
@dataclass
class RoutingDecision:
    schema_version: str; task_id: str; created_at: str; selected_agents: list[str]; missing_capabilities: list[str]; differentiation_requests: list[dict]; rejected_candidates: list[dict]; rationale: list[str]
    def to_dict(self): return asdict(self)
def route(workspace: Path, task_id: str, required_capabilities: list[str], created_at: str, required_roles: list[str]|None=None):
    agents=load_agents(workspace); selected=[]; missing=[]; rejected=[]; rationale=[]; required_roles=required_roles or []
    for role in required_roles:
        caps_for_role=[cap for cap in required_capabilities if any(cap in a.contract.capabilities for a in agents if a.role==role)]
        rationale.append(f"Capability graph requires role {role} for task capabilities")
    for role in required_roles:
        candidates=[a for a in agents if a.role==role]; eligible=[a for a in candidates if a.health in {"ready","degraded"} and a.contract.readiness!="failed"]
        if eligible:
            chosen=sorted(eligible,key=lambda a:(a.load,-agent_memory_score(workspace,a.agent_id),a.agent_id))[0]; selected.append(chosen.agent_id); rationale.append(f"{chosen.agent_id} selected for {role} because it is {chosen.health} with memory score {agent_memory_score(workspace,chosen.agent_id):.2f}")
        else:
            missing.append(f"role:{role}"); rationale.append(f"No eligible agent found for role {role}")
            rejected += [{"agent_id":c.agent_id,"reason":f"health={c.health} readiness={c.contract.readiness}"} for c in candidates]
    for cap in required_capabilities:
        if not any(cap in a.contract.capabilities and a.health in {"ready","degraded"} for a in agents) and cap not in missing: missing.append(cap)
    diffs=[{"role":m.split(":",1)[1],"reason":f"missing role {m.split(':',1)[1]}"} for m in missing if m.startswith("role:")]
    return RoutingDecision("0.1",task_id,created_at,selected,missing,diffs,rejected,rationale)
