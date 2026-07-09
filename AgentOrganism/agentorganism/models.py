from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any

READINESS = {"ready", "ready_with_warnings", "failed", "blocked", "not_evaluated"}
AGENT_HEALTH = {"ready", "busy", "degraded", "stale", "failed", "quarantined", "retired"}

@dataclass
class CapabilityContract:
    agent_id: str
    role: str
    description: str
    capabilities: list[str]
    limitations: list[str]
    inputs_supported: list[str]
    outputs_produced: list[str]
    tools_required: list[str]
    commands_allowed: list[str]
    commands_forbidden: list[str]
    evaluation_commands: list[str]
    readiness: str
    confidence: float
    lineage_ref: str | None = None
    def __post_init__(self):
        if not self.agent_id or not self.role: raise ValueError("agent_id and role are required")
        if not self.capabilities: raise ValueError("capabilities are required")
        if self.readiness not in READINESS: raise ValueError(f"unknown readiness {self.readiness}")
        if not 0.0 <= self.confidence <= 1.0: raise ValueError("confidence must be between 0.0 and 1.0")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data: dict[str, Any]): return cls(**{k: data.get(k) for k in cls.__dataclass_fields__})

@dataclass
class EvaluationRef:
    readiness: str
    evidence: list[str]
    evaluated_at: str
    evaluation_path: str | None = None
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data): return None if not data else cls(**{k: data.get(k) for k in cls.__dataclass_fields__})

@dataclass
class LineageRef:
    agentmitosis_clone_id: str
    parent_agent_id: str
    generation: int
    lineage_path: str | None = None
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data): return None if not data else cls(**{k: data.get(k) for k in cls.__dataclass_fields__})

@dataclass
class AgentRecord:
    agent_id: str
    role: str
    workspace: str
    generation: int
    parent_agent_id: str | None
    contract: CapabilityContract
    health: str
    load: float
    created_at: str
    updated_at: str
    last_evaluation: EvaluationRef | None = None
    lineage: LineageRef | None = None
    failure_count: int = 0
    def __post_init__(self):
        if self.health not in AGENT_HEALTH: raise ValueError(f"unknown health {self.health}")
        if not 0.0 <= self.load <= 1.0: raise ValueError("load must be between 0.0 and 1.0")
    def to_dict(self):
        d=asdict(self); d["contract"]=self.contract.to_dict(); d["last_evaluation"]=self.last_evaluation.to_dict() if self.last_evaluation else None; d["lineage"]=self.lineage.to_dict() if self.lineage else None; return d
    @classmethod
    def from_dict(cls, data):
        vals={k:data.get(k) for k in cls.__dataclass_fields__}; vals["contract"]=CapabilityContract.from_dict(data["contract"]); vals["last_evaluation"]=EvaluationRef.from_dict(data.get("last_evaluation")); vals["lineage"]=LineageRef.from_dict(data.get("lineage")); vals["failure_count"]=data.get("failure_count",0); return cls(**vals)

@dataclass
class OrganismConfig:
    schema_version: str; organism_id: str; root: str; created_at: str; updated_at: str; stem_agent_id: str; agentmitosis_mode: str="import"; agentmitosis_path: str|None=None
    def to_dict(self): return asdict(self)

@dataclass
class StemSelfModel:
    schema_version: str; stem_agent_id: str; created_at: str; updated_at: str; capabilities: list[str]; limitations: list[str]; known_roles: list[str]; known_organs: list[str]; authority: list[str]; agentmitosis_available: bool; evidence: list[str]
    def to_dict(self): return asdict(self)

@dataclass
class WorkflowStep:
    step_id: str; role: str; capabilities: list[str]
    def to_dict(self): return asdict(self)

@dataclass
class TaskRecord:
    schema_version: str; task_id: str; user_request: str; workspace: str; status: str; created_at: str; updated_at: str; required_capabilities: list[str]=field(default_factory=list); risk_level: str="medium"; plan_path: str|None=None; routing_path: str|None=None; summary_path: str|None=None; readiness: str="not_evaluated"
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data): return cls(**{k:data.get(k) for k in cls.__dataclass_fields__})

@dataclass
class TaskPlan:
    schema_version: str; task_id: str; workflow_type: str; required_roles: list[str]; required_capabilities: list[str]; steps: list[WorkflowStep]; evaluation_criteria: list[str]; integration_strategy: str
    def to_dict(self):
        d=asdict(self); d["steps"]=[s.to_dict() for s in self.steps]; return d
    @classmethod
    def from_dict(cls, data):
        vals={k:data.get(k) for k in cls.__dataclass_fields__}; vals["steps"]=[WorkflowStep(**s) for s in data.get("steps",[])]; return cls(**vals)

@dataclass
class AssignmentRecord:
    schema_version: str; assignment_id: str; task_id: str; agent_id: str; role: str; status: str; instructions: str; input_paths: list[str]; output_dir: str; created_at: str; updated_at: str; result_path: str|None=None
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data): return cls(**{k:data.get(k) for k in cls.__dataclass_fields__})
