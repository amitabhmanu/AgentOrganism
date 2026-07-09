from __future__ import annotations
import sys
from pathlib import Path
from .constants import SCHEMA_VERSION, STEM_AGENT_ID
from .jsonio import write_json
from .models import StemSelfModel
from .organs import known_organs
from .paths import organism_dir
from .roles import known_roles
from .timeutil import utc_now

def detect_agentmitosis(agentmitosis_path: str|None=None):
    evidence=[]
    if agentmitosis_path and agentmitosis_path not in sys.path: sys.path.insert(0, agentmitosis_path)
    try:
        import agentmitosis  # noqa
        evidence.append("AgentMitosis import succeeded"); return True,evidence
    except Exception as exc:
        evidence.append(f"AgentMitosis import failed: {exc}"); return False,evidence

def build_self_model(workspace: Path, agentmitosis_path: str|None=None):
    available,evidence=detect_agentmitosis(agentmitosis_path); now=utc_now()
    return StemSelfModel(SCHEMA_VERSION,STEM_AGENT_ID,now,now,["self_model_generation","agent_registry_management","task_routing","workflow_orchestration"],["does not perform unrestricted autonomous edits","requires AgentMitosis for clone materialization"],known_roles(),known_organs(),["differentiate_agents","register_agents","route_tasks"],available,evidence)
def write_self_model(workspace: Path, agentmitosis_path: str|None=None):
    model=build_self_model(workspace,agentmitosis_path); write_json(organism_dir(workspace)/"stem.self-model.json", model.to_dict()); return model
