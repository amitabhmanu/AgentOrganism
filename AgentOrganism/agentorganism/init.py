from __future__ import annotations
from pathlib import Path
from .constants import SCHEMA_VERSION, STEM_AGENT_ID
from .custom_agents import write_profiles
from .governance import write_default_governance
from .jsonio import write_json
from .models import OrganismConfig
from .organs import ORGANS
from .paths import organism_dir
from .registry import init_registry
from .self_model import write_self_model
from .timeutil import utc_now

def initialize(workspace: Path, agentmitosis_path: str|None=None, force=False):
    workspace=workspace.resolve(); org=organism_dir(workspace); cfg=org/"organism.json"
    if cfg.exists() and not force: raise FileExistsError(f"AgentOrganism already initialized at {org}")
    now=utc_now(); config=OrganismConfig(SCHEMA_VERSION,"agentorganism-local",".",now,now,STEM_AGENT_ID,"import",agentmitosis_path)
    write_json(cfg, config.to_dict()); write_default_governance(workspace); init_registry(workspace)
    write_json(org/"registry"/"tissues.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"tissues":[{"tissue_id":"quality-tissue","name":"Quality Tissue","roles":["documentation","testing","security"],"description":"Agents that review repository quality."}]})
    write_json(org/"registry"/"organs.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"organs":list(ORGANS.values())})
    for f in ["tasks","memory","runs","agents"]: (org/f).mkdir(parents=True,exist_ok=True)
    write_profiles(workspace)
    write_json(org/"memory"/"performance.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"agents":{}})
    write_json(org/"memory"/"capability-gaps.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"gaps":[]})
    write_json(org/"memory"/"routing-history.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"decisions":[]})
    write_json(org/"registry"/"specialization-requests.json", {"schema_version":SCHEMA_VERSION,"updated_at":now,"requests":[]})
    write_self_model(workspace, agentmitosis_path); return config
