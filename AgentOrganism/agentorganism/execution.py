from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from .errors import GovernanceError
from .governance import load_governance
from .paths import normalize_path, organism_dir

def command_key(args: list[str]) -> str:
    if len(args) >= 3 and Path(args[0]).name.lower().startswith("python") and args[1:3] == ["-m","pytest"]:
        return "python -m pytest"
    if len(args) >= 3 and Path(args[0]).name.lower().startswith("python") and args[1:3] == ["-m","compileall"]:
        return "python -m compileall"
    if len(args) >= 3 and Path(args[0]).resolve() == Path(sys.executable).resolve() and args[1:3] == ["-m","pytest"]:
        return "python -m pytest"
    if len(args) >= 3 and Path(args[0]).resolve() == Path(sys.executable).resolve() and args[1:3] == ["-m","compileall"]:
        return "python -m compileall"
    return " ".join(args[:3])

def _is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False

def _allowed_cwd(workspace: Path, cwd: Path, policy: dict) -> bool:
    roots=policy.get("execution",{}).get("allowed_cwd_roots",[".",".agentorganism/tasks"])
    resolved=cwd.resolve()
    for root in roots:
        base=(organism_dir(workspace)/"tasks") if root==".agentorganism/tasks" else (workspace/root).resolve()
        if _is_within(resolved,base):
            return True
    return False

def ensure_command_allowed(workspace: Path, args: list[str], cwd: Path, shell: bool=False) -> str:
    policy=load_governance(workspace)
    if shell or policy.get("execution",{}).get("allow_shell",False) is not False:
        raise GovernanceError("Shell execution is not allowed")
    key=command_key(args)
    command_text=" ".join(args)
    if any(pattern.lower() in command_text.lower() for pattern in policy.get("commands",{}).get("forbidden_patterns",[])):
        raise GovernanceError(f"Command contains forbidden pattern: {command_text}")
    if key not in policy.get("commands",{}).get("allowed",[]):
        raise GovernanceError(f"Command is not allowed: {key}")
    if not _allowed_cwd(workspace,cwd,policy):
        raise GovernanceError(f"Command cwd is outside allowed execution roots: {cwd}")
    return key

def run_governed_command(workspace: Path, args: list[str], cwd: Path, timeout: int|None=None, extra_env: dict[str,str]|None=None) -> dict:
    workspace=workspace.resolve(); cwd=cwd.resolve(); key=ensure_command_allowed(workspace,args,cwd,False)
    policy=load_governance(workspace)
    timeout=timeout or int(policy.get("execution",{}).get("timeout_seconds",30))
    env=os.environ.copy()
    if policy.get("execution",{}).get("python_dont_write_bytecode",True):
        env["PYTHONDONTWRITEBYTECODE"]="1"
    if extra_env:
        env.update(extra_env)
    started=time.perf_counter()
    try:
        completed=subprocess.run(args,cwd=str(cwd),capture_output=True,text=True,timeout=timeout,env=env)
        status="passed" if completed.returncode==0 else "failed"
        return {"command_key":key,"command":args,"cwd":normalize_path(cwd),"status":status,"exit_code":completed.returncode,"duration_seconds":round(time.perf_counter()-started,3),"stdout":completed.stdout[-4000:],"stderr":completed.stderr[-4000:]}
    except subprocess.TimeoutExpired as exc:
        return {"command_key":key,"command":args,"cwd":normalize_path(cwd),"status":"failed","exit_code":None,"duration_seconds":round(time.perf_counter()-started,3),"stdout":(exc.stdout or "")[-4000:],"stderr":(exc.stderr or "")[-4000:],"error":"timeout"}
