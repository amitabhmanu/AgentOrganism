from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .constants import SCHEMA_VERSION
from .execution import run_governed_command
from .paths import normalize_path

SECRET_PATTERNS = [".env", "secret", "secrets", ".pem", ".key"]
UNSAFE_PATTERNS = ["git reset --hard", "rm -rf", "format ", "del "]


@dataclass
class WorkLoopContext:
    workspace: Path
    task_id: str
    agent_id: str
    role: str
    instructions: str
    target_workspace: Path
    output_dir: Path
    files: list[Path]


@dataclass
class WorkLoopResult:
    findings: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=lambda: ["output.md"])
    specialization_requests: list[dict[str, Any]] = field(default_factory=list)
    generated_workspace: Path | None = None


def run_work_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    loops = {
        "documentation": documentation_loop,
        "testing": testing_loop,
        "product": product_loop,
        "developer": developer_loop,
        "math-developer": math_developer_loop,
        "security": security_loop,
    }
    loop = loops.get(ctx.role, unsupported_loop)
    return loop(ctx)


def documentation_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    result = WorkLoopResult(limitations=["Static documentation review only"])
    docs = [p for p in ctx.files if p.suffix.lower() == ".md" or "docs" in p.parts]
    result.findings.append({"severity": "info", "title": "Repository files scanned", "body": f"Scanned {len(ctx.files)} files.", "evidence": []})
    if docs:
        result.findings.append({"severity": "info", "title": "Documentation present", "body": f"Found {len(docs)} documentation files.", "evidence": [normalize_path(p) for p in docs[:10]]})
    else:
        result.warnings.append("No documentation files found")
    return result


def testing_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    result = WorkLoopResult(limitations=["Testing review is local and command-limited"])
    tests = [p for p in ctx.files if "test" in p.name.lower() or "tests" in p.parts]
    if not tests:
        result.warnings.append("No tests detected")
        result.findings.append({"severity": "warning", "title": "Test gap", "body": "No likely tests were found.", "evidence": []})
        return result
    result.findings.append({"severity": "info", "title": "Tests detected", "body": f"Found {len(tests)} likely test files.", "evidence": [normalize_path(p) for p in tests[:10]]})
    args=[sys.executable,"-m","pytest","-q","-o",f"cache_dir={ctx.output_dir / 'pytest_cache'}"]
    try:
        completed=run_governed_command(ctx.workspace,args,ctx.target_workspace)
        evidence=f"{completed['command_key']} in {completed['cwd']} exited {completed['exit_code']} after {completed['duration_seconds']}s"
        result.findings.append({"severity":"info" if completed["status"]=="passed" else "warning","title":"Pytest execution","body":f"Exit code {completed['exit_code']}.","evidence":[evidence]})
        if completed["status"]!="passed":
            result.warnings.append("Pytest did not pass")
    except Exception as exc:
        result.warnings.append(f"Pytest execution denied or failed: {exc}")
    return result


def product_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    use_case = ctx.instructions or "Build a simple calculator with add and subtract operations."
    return WorkLoopResult(
        findings=[
            {"severity": "info", "title": "Use case framed", "body": use_case, "evidence": []},
            {"severity": "info", "title": "Acceptance criteria", "body": "Generated app should include source code, pytest tests, and pass the local test command.", "evidence": []},
        ],
        limitations=["Rule-based product analysis only"],
    )


def developer_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    request = (ctx.instructions or "").lower()
    if any(word in request for word in ["calculator", "divide", "multiply", "arithmetic", "math"]):
        return WorkLoopResult(
            findings=[{"severity": "info", "title": "Super-specialist requested", "body": "Arithmetic implementation should be handled by math-developer.", "evidence": []}],
            limitations=["Generic developer delegated arithmetic implementation to a super-specialist"],
            specialization_requests=[{"requesting_agent_id": ctx.agent_id, "requesting_role": ctx.role, "requested_role": "math-developer", "reason": "Calculator use case requires arithmetic operation implementation.", "capabilities_needed": ["math_implementation", "python_implementation"]}],
        )
    if "palindrome" in request:
        app_dir = ctx.output_dir / "developed_app"
        write_generated_app(
            app_dir,
            """def is_palindrome(text: str) -> bool:\n    cleaned = ''.join(ch.lower() for ch in text if ch.isalnum())\n    return cleaned == cleaned[::-1]\n""",
            """from app import is_palindrome\n\ndef test_palindrome_phrase():\n    assert is_palindrome(\"Never odd or even\")\n\ndef test_not_palindrome():\n    assert not is_palindrome(\"agent\")\n""",
            ctx.instructions,
            "Generated App",
        )
        return generated_app_result(ctx, app_dir, "Palindrome utility implemented", "Created app.py, test_app.py, and README.md in the developed app artifact workspace.", "Deterministic small Python implementation only")
    return WorkLoopResult(
        findings=[{"severity": "warning", "title": "No implementation template", "body": "Generic developer did not find a deterministic implementation template for this use case.", "evidence": []}],
        warnings=["No implementation template matched"],
        limitations=["Generic developer can only implement known small use cases in MVP"],
    )


def math_developer_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    app_dir = ctx.output_dir / "developed_app"
    write_generated_app(
        app_dir,
        """def add(a: float, b: float) -> float:\n    return a + b\n\ndef subtract(a: float, b: float) -> float:\n    return a - b\n\ndef multiply(a: float, b: float) -> float:\n    return a * b\n\ndef divide(a: float, b: float) -> float:\n    if b == 0:\n        raise ValueError(\"cannot divide by zero\")\n    return a / b\n""",
        """import pytest\nfrom app import add, subtract, multiply, divide\n\ndef test_add():\n    assert add(2, 3) == 5\n\ndef test_subtract():\n    assert subtract(7, 4) == 3\n\ndef test_multiply():\n    assert multiply(3, 4) == 12\n\ndef test_divide():\n    assert divide(8, 2) == 4\n\ndef test_divide_by_zero():\n    with pytest.raises(ValueError):\n        divide(1, 0)\n""",
        ctx.instructions,
        "Generated Calculator",
    )
    return generated_app_result(ctx, app_dir, "Calculator module implemented by math-developer", "Created arithmetic app.py, test_app.py, and README.md in the developed app artifact workspace.", "Focused deterministic arithmetic implementation only")


def security_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    result = WorkLoopResult(limitations=["Static pattern review only"])
    suspicious = [p for p in ctx.files if any(pattern in p.name.lower() for pattern in SECRET_PATTERNS)]
    if suspicious:
        result.warnings.append("Secret-like files detected")
        result.findings.append({"severity": "warning", "title": "Secret-like files", "body": f"Found {len(suspicious)} suspicious file names.", "evidence": [normalize_path(p) for p in suspicious[:10]]})
    hits = []
    for path in ctx.files:
        if path.suffix.lower() in {".py", ".ps1", ".sh", ".bat", ".cmd"}:
            text = path.read_text(encoding="utf-8", errors="ignore")[:20000]
            if any(pattern in text.lower() for pattern in UNSAFE_PATTERNS):
                hits.append(path)
    if hits:
        result.warnings.append("Unsafe command patterns detected")
        result.findings.append({"severity": "warning", "title": "Unsafe command patterns", "body": f"Found {len(hits)} files with risky command patterns.", "evidence": [normalize_path(p) for p in hits[:10]]})
    if not suspicious and not hits:
        result.findings.append({"severity": "info", "title": "No basic security warnings", "body": "No secret-like files or unsafe command patterns found.", "evidence": []})
    return result


def unsupported_loop(ctx: WorkLoopContext) -> WorkLoopResult:
    return WorkLoopResult(
        findings=[{"severity": "warning", "title": "Unsupported role", "body": f"No work loop is registered for role {ctx.role}.", "evidence": []}],
        warnings=[f"No work loop for role {ctx.role}"],
        limitations=["Unsupported role in MVP work-loop runtime"],
    )


def write_generated_app(app_dir: Path, module: str, tests: str, instructions: str, title: str) -> None:
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "app.py").write_text(module, encoding="utf-8")
    (app_dir / "test_app.py").write_text(tests, encoding="utf-8")
    (app_dir / "README.md").write_text(f"# {title}\n\nUse case: {instructions}\n", encoding="utf-8")


def generated_app_result(ctx: WorkLoopContext, app_dir: Path, title: str, body: str, limitation: str) -> WorkLoopResult:
    return WorkLoopResult(
        findings=[{"severity": "info", "title": title, "body": body, "evidence": [normalize_path(app_dir / "app.py"), normalize_path(app_dir / "test_app.py"), normalize_path(app_dir / "README.md")]}],
        limitations=[limitation, "Generated through bounded assignment work loop"],
        generated_workspace=app_dir,
    )
