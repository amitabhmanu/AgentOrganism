from __future__ import annotations
from pathlib import Path
from .constants import SCHEMA_VERSION, STEM_AGENT_ID
from .errors import GovernanceError
from .jsonio import read_json, write_json
from .paths import organism_dir

def default_governance():
    return {"schema_version":SCHEMA_VERSION,"clone_creation":{"allowed_callers":[STEM_AGENT_ID],"max_generation":2,"max_agents":12,"max_specializations_per_task":3,"require_evaluation_before_registration":True,"accepted_readiness":["ready"],"delegation":{"developer":["math-developer","api-developer","unit-test-specialist"],"math-developer":["unit-test-specialist"],"testing":["unit-test-specialist"]}},"agent_runtime":{"backend":"deterministic","executable":"codex","timeout_seconds":180,"allow_deterministic_fallback":False},"commands":{"allowed":["python -m pytest","python -m compileall"],"forbidden_patterns":["rm ","del ","format ","git reset --hard"]},"execution":{"allow_shell":False,"timeout_seconds":30,"allowed_cwd_roots":[".",".agentorganism/tasks"],"python_dont_write_bytecode":True},"recovery":{"enabled":True,"max_repair_attempts":2,"repairable_workflows":["software-development"],"repair_roles":["developer","math-developer"]},"writes":{"allowed_roots":[".agentorganism/tasks"],"shared_workspace_writes":False},"health":{"quarantine_after_failures":2,"stale_after_days":14}}
def governance_path(workspace: Path): return organism_dir(workspace)/"governance.json"
def load_governance(workspace: Path): return read_json(governance_path(workspace)) if governance_path(workspace).exists() else default_governance()
def write_default_governance(workspace: Path): return write_json(governance_path(workspace), default_governance())
def ensure_can_differentiate(policy: dict, caller: str):
    if caller not in policy.get("clone_creation",{}).get("allowed_callers",[]): raise GovernanceError(f"{caller} is not allowed to differentiate agents")
def ensure_delegation_allowed(policy: dict, caller_role: str, child_role: str):
    allowed=policy.get("clone_creation",{}).get("delegation",{}).get(caller_role,[])
    if child_role not in allowed: raise GovernanceError(f"{caller_role} cannot request specialization as {child_role}")
def accepted_readiness(policy: dict, accept_warnings=False):
    values=set(policy.get("clone_creation",{}).get("accepted_readiness",["ready"]));
    if accept_warnings: values.add("ready_with_warnings")
    return values
def command_allowed(policy: dict, command: str):
    if any(p.lower() in command.lower() for p in policy.get("commands",{}).get("forbidden_patterns",[])): return False
    return any(command.startswith(a) for a in policy.get("commands",{}).get("allowed",[]))
