from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .errors import AgentOrganismError
from .governance import load_governance
from .jsonio import write_json
from .paths import ensure_under, normalize_path, organism_dir, task_dir
from .roles import ROLE_TEMPLATES
from .work_loop import WorkLoopContext, WorkLoopResult, run_work_loop


RESULT_SCHEMA={
    "type":"object",
    "additionalProperties":False,
    "required":["findings","warnings","limitations","artifacts","specialization_requests","generated_workspace"],
    "properties":{
        "findings":{"type":"array","items":{
            "type":"object",
            "additionalProperties":False,
            "required":["severity","title","body","evidence"],
            "properties":{
                "severity":{"type":"string","enum":["info","warning","error"]},
                "title":{"type":"string"},
                "body":{"type":"string"},
                "evidence":{"type":"array","items":{"type":"string"}},
            },
        }},
        "warnings":{"type":"array","items":{"type":"string"}},
        "limitations":{"type":"array","items":{"type":"string"}},
        "artifacts":{"type":"array","items":{"type":"string"}},
        "specialization_requests":{"type":"array","items":{
            "type":"object",
            "additionalProperties":False,
            "required":["requesting_agent_id","requesting_role","requested_role","reason","capabilities_needed"],
            "properties":{
                "requesting_agent_id":{"type":"string"},
                "requesting_role":{"type":"string"},
                "requested_role":{"type":"string"},
                "reason":{"type":"string"},
                "capabilities_needed":{"type":"array","items":{"type":"string"}},
            },
        }},
        "generated_workspace":{"type":["string","null"]},
    },
}


@dataclass
class AgentProfile:
    role: str
    instructions: str
    capabilities: list[str]
    limitations: list[str]
    tools: list[str]
    sandbox: str
    context_policy: dict[str,Any]
    output_schema: dict[str,Any]
    may_request_specialization: bool

    def to_dict(self):
        return asdict(self)


def make_profile(role: str) -> AgentProfile:
    template=ROLE_TEMPLATES[role]
    mutating=role in {"developer","math-developer","api-developer","unit-test-specialist"}
    instructions=(
        f"You are the {role} cell in AgentOrganism. {template['description']} "
        "Honor the capability contract and state uncertainty as a limitation. "
        "Return only the requested structured result. Never modify the source repository. "
        + ("Create or repair files only inside the assignment output directory. " if mutating else "Perform a report-only analysis. ")
        + "Request further specialization only when the current capability contract is insufficient."
    )
    return AgentProfile(
        role=role,
        instructions=instructions,
        capabilities=list(template["capabilities"]),
        limitations=list(template["limitations"]),
        tools=["read_files","search_files"]+(["write_task_artifacts"] if mutating else []),
        sandbox="workspace-write" if mutating else "read-only",
        context_policy={"max_files":300,"max_file_bytes":20000,"include_task_memory":True,"include_lineage":True},
        output_schema=RESULT_SCHEMA,
        may_request_specialization="specialization_request" in template["capabilities"],
    )


def write_profiles(workspace: Path) -> list[Path]:
    root=organism_dir(workspace)/"agents"/"profiles"
    return [write_json(root/f"{role}.json",make_profile(role).to_dict()) for role in sorted(ROLE_TEMPLATES)]


def build_prompt(ctx: WorkLoopContext, profile: AgentProfile) -> str:
    files="\n".join(f"- {normalize_path(path)}" for path in ctx.files[:profile.context_policy["max_files"]])
    return "\n".join([
        profile.instructions,
        "",
        f"Agent ID: {ctx.agent_id}",
        f"Role: {ctx.role}",
        f"Task: {ctx.instructions}",
        f"Read target: {normalize_path(ctx.target_workspace)}",
        f"Write boundary: {normalize_path(ctx.output_dir)}",
        "Capabilities: "+", ".join(profile.capabilities),
        "Known limitations: "+", ".join(profile.limitations),
        "",
        "Available files:",
        files or "- none",
    ])


class CodexCliRuntime:
    name="codex"

    def __init__(self, executable: str="codex", timeout_seconds: int=180):
        self.executable=executable
        self.timeout_seconds=timeout_seconds

    def available(self) -> bool:
        return shutil.which(self.executable) is not None

    def probe(self) -> dict:
        path=shutil.which(self.executable)
        if not path:
            return {"available":False,"executable":None,"version":None,"error":"Codex CLI was not found on PATH"}
        try:
            completed=subprocess.run([self.executable,"--version"],text=True,capture_output=True,timeout=10,shell=False)
        except (OSError,subprocess.TimeoutExpired) as exc:
            return {"available":False,"executable":path,"version":None,"error":str(exc)}
        return {
            "available":completed.returncode==0,
            "executable":path,
            "version":completed.stdout.strip() or None,
            "error":completed.stderr.strip() or None if completed.returncode else None,
        }

    def run(self, ctx: WorkLoopContext, profile: AgentProfile) -> dict:
        if not self.available():
            raise AgentOrganismError("Codex CLI is not available")
        td=task_dir(ctx.workspace,ctx.task_id)
        ensure_under(ctx.output_dir,td).mkdir(parents=True,exist_ok=True)
        schema_path=ctx.output_dir/"codex-output-schema.json"
        result_path=ctx.output_dir/"codex-result.json"
        events_path=ctx.output_dir/"codex-events.jsonl"
        write_json(schema_path,profile.output_schema)
        cwd=td if profile.sandbox=="workspace-write" else ctx.target_workspace.resolve()
        args=[
            self.executable,"exec","--json","--sandbox",profile.sandbox,
            "--skip-git-repo-check","--output-schema",str(schema_path),
            "--output-last-message",str(result_path),"-C",str(cwd),build_prompt(ctx,profile),
        ]
        try:
            completed=subprocess.run(args,cwd=cwd,text=True,capture_output=True,timeout=self.timeout_seconds,shell=False)
        except (OSError,subprocess.TimeoutExpired) as exc:
            raise AgentOrganismError(f"Codex custom agent failed to start: {exc}") from exc
        events_path.write_text(completed.stdout,encoding="utf-8")
        if completed.returncode!=0:
            raise AgentOrganismError(f"Codex custom agent exited {completed.returncode}: {completed.stderr[-2000:]}")
        if not result_path.exists():
            raise AgentOrganismError("Codex custom agent did not produce a structured result")
        return json.loads(result_path.read_text(encoding="utf-8"))


class FakeCodexRuntime:
    name="codex-fake"

    def __init__(self, result: dict):
        self.result=result
        self.calls=[]

    def available(self):
        return True

    def run(self, ctx: WorkLoopContext, profile: AgentProfile):
        self.calls.append((ctx,profile))
        return dict(self.result)


def _validate_result(ctx: WorkLoopContext, data: dict) -> WorkLoopResult:
    missing=[name for name in RESULT_SCHEMA["required"] if name not in data]
    if missing:
        raise AgentOrganismError(f"Codex result missing fields: {', '.join(missing)}")
    generated=data.get("generated_workspace")
    generated_path=ensure_under(Path(generated),ctx.output_dir) if generated else None
    return WorkLoopResult(
        findings=list(data["findings"]),
        warnings=list(data["warnings"]),
        limitations=list(data["limitations"]),
        artifacts=list(data["artifacts"]),
        specialization_requests=list(data["specialization_requests"]),
        generated_workspace=generated_path,
    )


def run_custom_agent(ctx: WorkLoopContext, runtime=None) -> tuple[WorkLoopResult,str]:
    policy=load_governance(ctx.workspace).get("agent_runtime",{})
    backend=policy.get("backend","deterministic")
    runtime=runtime or CodexCliRuntime(
        executable=policy.get("executable","codex"),
        timeout_seconds=int(policy.get("timeout_seconds",180)),
    )
    if backend=="deterministic":
        return run_work_loop(ctx),"deterministic"
    if backend not in {"codex","auto"}:
        raise AgentOrganismError(f"Unknown agent runtime backend: {backend}")
    try:
        return _validate_result(ctx,runtime.run(ctx,make_profile(ctx.role))),runtime.name
    except Exception:
        if backend=="auto" and policy.get("allow_deterministic_fallback",False):
            return run_work_loop(ctx),"deterministic-fallback"
        raise


def runtime_status(workspace: Path, runtime=None) -> dict:
    policy=load_governance(workspace).get("agent_runtime",{})
    runtime=runtime or CodexCliRuntime(
        executable=policy.get("executable","codex"),
        timeout_seconds=int(policy.get("timeout_seconds",180)),
    )
    probe=runtime.probe() if hasattr(runtime,"probe") else {"available":runtime.available()}
    return {"configured_backend":policy.get("backend","deterministic"),"configured_executable":policy.get("executable","codex"),"fallback_enabled":policy.get("allow_deterministic_fallback",False),"codex":probe}


def runtime_smoke_test(workspace: Path, runtime=None) -> dict:
    root=task_dir(workspace,"runtime-smoke-test")
    target=root/"empty-input"
    output=root/"outputs"/"runtime-smoke"
    target.mkdir(parents=True,exist_ok=True)
    output.mkdir(parents=True,exist_ok=True)
    ctx=WorkLoopContext(
        workspace=workspace,
        task_id="runtime-smoke-test",
        agent_id="runtime-smoke-agent",
        role="documentation",
        instructions="Confirm that the custom-agent runtime works. Do not inspect files. Return one informational finding.",
        target_workspace=target,
        output_dir=output,
        files=[],
    )
    result,name=run_custom_agent(ctx,runtime)
    report={"runtime":name,"status":"passed","findings":result.findings,"warnings":result.warnings}
    write_json(output/"smoke-result.json",report)
    return report
