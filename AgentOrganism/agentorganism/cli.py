from __future__ import annotations
import argparse, sys
from pathlib import Path
from .differentiation import differentiate
from .custom_agents import runtime_smoke_test,runtime_status
from .errors import AgentOrganismError, GovernanceError
from .governance import governance_path
from .init import initialize
from .jsonio import read_json,write_json
from .organs import ORGANS
from .mitosis_adapter import RealMitosisAdapter
from .paths import organism_dir
from .registry import load_agents
from .self_model import write_self_model
from .status import status_summary
from .tasks import create_task, load_task, write_plan
from .workflow import run_task

def build_parser():
    parser=argparse.ArgumentParser(prog="agentorganism"); parser.add_argument("--workspace",default="."); parser.add_argument("--json",action="store_true"); sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("init"); p.add_argument("--agentmitosis-path",default=str(Path.cwd().parent/"AgentMitosis")); p.add_argument("--force",action="store_true")
    sub.add_parser("self-model"); sub.add_parser("status")
    p=sub.add_parser("agents"); p.add_argument("--role"); p.add_argument("--health")
    p=sub.add_parser("differentiate"); p.add_argument("--role",required=True); p.add_argument("--name"); p.add_argument("--source"); p.add_argument("--accept-warnings",action="store_true")
    runtime=sub.add_parser("runtime"); rs=runtime.add_subparsers(dest="runtime_command",required=True)
    rs.add_parser("status")
    rs.add_parser("smoke-test")
    p=rs.add_parser("set"); p.add_argument("backend",choices=["codex","deterministic","auto"]); p.add_argument("--executable"); p.add_argument("--allow-fallback",action="store_true")
    task=sub.add_parser("task"); ts=task.add_subparsers(dest="task_command",required=True)
    p=ts.add_parser("submit"); p.add_argument("request"); p.add_argument("--risk",default="medium")
    p=ts.add_parser("plan"); p.add_argument("task_id"); p.add_argument("--workflow")
    p=ts.add_parser("run"); p.add_argument("task_id"); p.add_argument("--no-differentiate",action="store_true")
    p=ts.add_parser("show"); p.add_argument("task_id")
    tissue=sub.add_parser("tissue"); tissue.add_subparsers(dest="tissue_command",required=True).add_parser("list")
    organ=sub.add_parser("organ"); os=organ.add_subparsers(dest="organ_command",required=True); os.add_parser("list")
    p=os.add_parser("run"); p.add_argument("organ_id"); p.add_argument("--workspace",dest="target_workspace",default="."); p.add_argument("--use-case", dest="use_case"); p.add_argument("--no-differentiate",action="store_true")
    return parser

def main(argv=None):
    args=build_parser().parse_args(argv); workspace=Path(args.workspace).resolve()
    try:
        if args.command=="init": initialize(workspace,args.agentmitosis_path,args.force); print(f"Initialized AgentOrganism at {organism_dir(workspace)}"); return 0
        if args.command=="self-model":
            m=write_self_model(workspace,str(workspace.parent/"AgentMitosis")); print(f"Stem self-model written: {organism_dir(workspace)/'stem.self-model.json'}"); print(f"AgentMitosis: {'available' if m.agentmitosis_available else 'unavailable'}"); return 0
        if args.command=="status":
            s=status_summary(workspace); a=s["agents"]; print(f"Agents: {a.get('ready',0)} ready, {a.get('busy',0)} busy, {a.get('failed',0)} failed, {a.get('quarantined',0)} quarantined"); print(f"Active tasks: {s['active_tasks']}"); return 0
        if args.command=="agents":
            agents=load_agents(workspace)
            if args.role: agents=[a for a in agents if a.role==args.role]
            if args.health: agents=[a for a in agents if a.health==args.health]
            for a in agents: print(f"{a.agent_id}\t{a.role}\t{a.health}\t{a.contract.readiness}\t{a.workspace}")
            return 0
        if args.command=="differentiate":
            adapter=RealMitosisAdapter(workspace,str(workspace.parent/"AgentMitosis")); source=Path(args.source).resolve() if args.source else workspace; r=differentiate(workspace,adapter,args.role,args.name,source,args.accept_warnings)
            print(f"Differentiated {r.agent_id}"); print(f"Health: {r.health}"); print(f"Readiness: {r.contract.readiness}"); return 0
        if args.command=="runtime":
            if args.runtime_command=="set":
                policy=read_json(governance_path(workspace)); policy.setdefault("agent_runtime",{})["backend"]=args.backend
                policy["agent_runtime"]["allow_deterministic_fallback"]=bool(args.allow_fallback)
                if args.executable: policy["agent_runtime"]["executable"]=str(Path(args.executable).resolve())
                write_json(governance_path(workspace),policy)
            if args.runtime_command=="smoke-test":
                result=runtime_smoke_test(workspace)
                print(f"Runtime: {result['runtime']}")
                print(f"Smoke test: {result['status']}")
                return 0
            state=runtime_status(workspace)
            print(f"Backend: {state['configured_backend']}")
            print(f"Executable: {state['configured_executable']}")
            print(f"Fallback: {'enabled' if state['fallback_enabled'] else 'disabled'}")
            print(f"Codex CLI: {'available' if state['codex'].get('available') else 'unavailable'}")
            if state["codex"].get("version"): print(f"Version: {state['codex']['version']}")
            if state["codex"].get("error"): print(f"Diagnostic: {state['codex']['error']}")
            return 0
        if args.command=="task":
            if args.task_command=="submit": t=create_task(workspace,args.request,workspace,args.risk); print(f"Submitted {t.task_id}"); print(f"Required capabilities: {', '.join(t.required_capabilities) or 'none inferred'}"); return 0
            if args.task_command=="plan": p=write_plan(workspace,args.task_id,args.workflow); print(f"Planned {args.task_id}: {p.workflow_type}"); return 0
            if args.task_command=="run": summary=run_task(workspace,args.task_id,allow_differentiate=not args.no_differentiate); print(f"Completed {args.task_id}"); print(f"Summary: {summary}"); return 0
            if args.task_command=="show": t=load_task(workspace,args.task_id); print(f"Task: {t.task_id}"); print(f"Status: {t.status}"); print(f"Readiness: {t.readiness}"); print(f"Summary: {t.summary_path or ''}"); return 0
        if args.command=="tissue": print("quality-tissue\tdocumentation,testing,security"); return 0
        if args.command=="organ":
            if args.organ_command=="list":
                [print(f"{oid}\t{','.join(o['required_roles'])}") for oid,o in ORGANS.items()]
                return 0
            if args.organ_command=="run":
                if args.organ_id not in ORGANS: raise AgentOrganismError(f"Unknown organ {args.organ_id}")
                target=Path(args.target_workspace).resolve(); request=args.use_case or f"Run {args.organ_id}: {args.target_workspace}"; t=create_task(workspace,request,target,workflow_type=args.organ_id); write_plan(workspace,t.task_id,args.organ_id); summary=run_task(workspace,t.task_id,allow_differentiate=not args.no_differentiate); print(f"Completed {t.task_id}"); print(f"Summary: {summary}"); return 0
    except GovernanceError as exc: print(f"Governance denied: {exc}",file=sys.stderr); return 3
    except Exception as exc: print(f"Error: {exc}",file=sys.stderr); return 1
    return 0
