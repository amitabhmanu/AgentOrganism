# AgentOrganism Solution Design

## 1. Purpose

This document describes the technical design for AgentOrganism, a local-first orchestration runtime for differentiated agent networks.

AgentOrganism depends on AgentMitosis for cloning, specialization, clone evaluation, encoding, and clone lineage. AgentOrganism provides the organism layer above that substrate: stem self-modeling, agent registry, capability contracts, task routing, workflow organs, health monitoring, governance, memory, and integrated outputs.

The design follows `docs/AGENTORGANISM_BRD.md`.

## 2. Design Principles

- Operational self-awareness means explicit self-models, capabilities, limitations, authority, and evidence.
- AgentMitosis owns cloning; AgentOrganism owns coordination.
- Specialized agents must be registered with capability contracts before they can receive work.
- No capability should be trusted without readiness evidence.
- Routing decisions must be explainable.
- Transitional states are first-class so status does not look stale during active work.
- Local JSON artifacts are the MVP source of truth.
- All persistent writes should be atomic.
- Fake adapters and deterministic fixtures should cover the core before real-world validation.
- The biology metaphor must map to concrete modules, artifacts, and states.

## 3. System Overview

AgentOrganism runs as a local Python CLI and writes artifacts under `.agentorganism/`.

```text
User
  -> AgentOrganism CLI
    -> Self Model
    -> Registry
    -> Router
    -> Workflow Engine
    -> Governance
    -> AgentMitosis Adapter
      -> AgentMitosis
```

High-level lifecycle:

```text
sense -> model -> differentiate -> route -> execute -> evaluate -> integrate -> remember
```

Component ownership:

| Capability | AgentMitosis | AgentOrganism |
| --- | --- | --- |
| Workspace inspection | yes | consumes via adapter |
| Clone materialization | yes | requests through adapter |
| Clone specialization | yes | selects role intent and validates result |
| Clone evaluation | yes | enforces registration policy from result |
| Clone lineage | yes | imports reference |
| Agent registry | no | yes |
| Task routing | no | yes |
| Workflow organs | no | yes |
| Health and load | no | yes |
| Organism memory | no | yes |
| Governance | partial safety | yes |

## 4. Runtime Modes

### 4.1 MVP Local Mode

MVP mode uses:

- Python standard library for runtime
- `argparse` CLI
- JSON artifacts
- filesystem-backed registry
- fake AgentMitosis adapter in tests
- real AgentMitosis adapter for local use
- deterministic built-in executors for scenario workflows

### 4.2 Future Codex Delegation Mode

Future versions may add Codex thread delegation, where assignments can be sent to Codex threads or subagents. The MVP should still write assignment envelopes and outputs in a way that can later be consumed by such delegation.

### 4.3 Future Service Mode

Future versions may expose an API server or UI. Core logic should remain in pure modules so it can be wrapped by a service without rewriting the runtime.

## 5. Repository Structure

New sibling repository:

```text
C:\Users\Amitabh\projects\AgentOrganism
```

Recommended structure:

```text
AgentOrganism/
  pyproject.toml
  README.md
  docs/
    AGENTORGANISM_BRD.md
    AGENTORGANISM_SOLUTION_DESIGN.md
  agentorganism/
    __init__.py
    __main__.py
    cli.py
    constants.py
    errors.py
    models.py
    jsonio.py
    paths.py
    self_model.py
    roles.py
    registry.py
    governance.py
    routing.py
    tasks.py
    assignments.py
    workflow.py
    organs.py
    health.py
    memory.py
    evaluation.py
    integration.py
    mitosis_adapter.py
    status.py
  tests/
    fixtures/
      sample_python_project/
      no_tests_project/
      broken_project/
    test_agentorganism_models.py
    test_agentorganism_registry.py
    test_agentorganism_self_model.py
    test_agentorganism_routing.py
    test_agentorganism_tasks.py
    test_agentorganism_workflow.py
    test_agentorganism_cli.py
    test_agentorganism_scenarios.py
```

## 6. Artifact Layout

AgentOrganism writes local state under `.agentorganism/` in the active organism workspace.

```text
.agentorganism/
  organism.json
  stem.self-model.json
  governance.json
  registry/
    agents.json
    tissues.json
    organs.json
  tasks/
    <task-id>/
      task.json
      plan.json
      routing.json
      assignments/
        <assignment-id>.json
      outputs/
        <assignment-id>/
          output.md
          output.json
      evaluations/
        <assignment-id>.json
        workflow.json
      integration-summary.md
  memory/
    performance.json
    capability-gaps.json
    routing-history.json
  runs/
    <run-id>.json
```

Artifact rules:

- All JSON is pretty printed with stable key ordering.
- All writes use temp-file-then-replace.
- Paths inside JSON are slash-normalized.
- Timestamps use UTC ISO-8601 with `Z`.
- Status artifacts should be readable during long-running operations.

## 7. Core Modules

### 7.1 CLI

File: `agentorganism/cli.py`

Responsibilities:

- Parse command arguments.
- Resolve workspace paths.
- Load organism context.
- Dispatch to domain modules.
- Print concise summaries.
- Return stable exit codes.

Initial commands:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism status
python -m agentorganism agents
python -m agentorganism differentiate --role documentation
python -m agentorganism task submit "Review this repository"
python -m agentorganism task plan <task-id>
python -m agentorganism task run <task-id>
python -m agentorganism task show <task-id>
python -m agentorganism tissue list
python -m agentorganism organ run quality-review --workspace .
```

Exit codes:

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Validation or runtime error |
| 2 | CLI usage error |
| 3 | Governance denial |
| 4 | Required capability unavailable |

### 7.2 JSON I/O

File: `agentorganism/jsonio.py`

Responsibilities:

- Read JSON files.
- Write JSON files atomically.
- Create parent directories.
- Provide consistent serialization.

Atomic write approach:

1. Serialize payload to string.
2. Write to a unique temp file in the same directory.
3. Replace target path with temp file.

This matches the lesson from AgentMitosis lineage visibility: readers should never observe partial JSON.

### 7.3 Path Utilities

File: `agentorganism/paths.py`

Responsibilities:

- Resolve organism root.
- Normalize artifact paths.
- Validate writes under `.agentorganism/`.
- Validate assignment output paths.
- Prevent path traversal.

### 7.4 Self Model

File: `agentorganism/self_model.py`

Responsibilities:

- Build the stem self-model.
- Detect AgentMitosis availability.
- Detect local roles and organs.
- Describe base capabilities.
- Describe known limitations.
- Write `stem.self-model.json`.

MVP self-model can be deterministic and environment-based. Later versions may add LLM-generated narrative, but the core should remain structured.

### 7.5 Roles

File: `agentorganism/roles.py`

Responsibilities:

- Define built-in role templates.
- Convert roles into capability contracts.
- Map roles to AgentMitosis specialization names.
- Provide role-specific evaluation defaults.

Initial roles:

- `documentation`
- `testing`
- `security`
- `release`
- `frontend`

### 7.6 Registry

File: `agentorganism/registry.py`

Responsibilities:

- Load and save registered agents.
- Validate capability contracts.
- Add agents.
- Update health and load.
- Mark agents failed, quarantined, stale, or retired.
- Query agents by role, capability, readiness, and health.

Registry storage:

```text
.agentorganism/registry/agents.json
```

### 7.7 Governance

File: `agentorganism/governance.py`

Responsibilities:

- Enforce clone creation authority.
- Enforce command allow/deny policy.
- Enforce workspace write policy.
- Decide when user approval is required.
- Define quarantine policy.

MVP default policy:

- Only `stem-agent` may call differentiation.
- Agent work writes only under task output directories.
- Publishing, deleting, dependency installation, and broad shell operations are denied.
- Failed differentiation attempts are recorded.

### 7.8 Routing

File: `agentorganism/routing.py`

Responsibilities:

- Infer required capabilities from task text and workflow type.
- Rank candidate agents.
- Explain selection decisions.
- Decide when differentiation is needed.
- Avoid failed, quarantined, stale, or overloaded agents.

MVP routing is deterministic and rule-based.

Routing score inputs:

| Signal | Effect |
| --- | --- |
| Capability match | positive |
| Role match | positive |
| Ready health | positive |
| Current load | negative |
| Stale evaluation | negative |
| Limitation conflict | disqualify or negative |
| Failed/quarantined status | disqualify |
| Previous success | positive |

### 7.9 Tasks

File: `agentorganism/tasks.py`

Responsibilities:

- Create task IDs.
- Persist task records.
- Generate task plans.
- Track task status.
- Load and display task state.

Task statuses:

```text
submitted
planned
routing
running
evaluating
integrating
completed
failed
blocked
cancelled
```

### 7.10 Assignments

File: `agentorganism/assignments.py`

Responsibilities:

- Create per-agent assignment envelopes.
- Track assignment lifecycle.
- Store assignment outputs.
- Attach agent provenance.

Assignment statuses:

```text
pending
assigned
running
evaluating
completed
failed
skipped
```

### 7.11 Workflow Engine

File: `agentorganism/workflow.py`

Responsibilities:

- Execute task plans.
- Mark task and agent states before long-running work.
- Run assignment executors.
- Invoke evaluation.
- Invoke integration.
- Update memory and health.

MVP workflow execution can run deterministic built-in functions rather than live autonomous agents.

### 7.12 Organs

File: `agentorganism/organs.py`

Responsibilities:

- Define workflow organs.
- Map organs to required roles and capabilities.
- Generate task plans from organ definitions.

Initial organ: `quality-review`.

Quality-review roles:

- documentation
- testing
- security

### 7.13 Health

File: `agentorganism/health.py`

Responsibilities:

- Compute organism-level health.
- Detect stale agents.
- Apply health transitions.
- Produce status summaries.

Health states:

```text
ready
busy
degraded
stale
failed
quarantined
retired
```

### 7.14 Memory

File: `agentorganism/memory.py`

Responsibilities:

- Record completed tasks.
- Record routing decisions.
- Record agent performance.
- Record capability gaps.
- Recommend future specializations.

MVP memory is inspectable JSON.

### 7.15 Evaluation

File: `agentorganism/evaluation.py`

Responsibilities:

- Evaluate assignment outputs.
- Evaluate workflow outputs.
- Record evidence.
- Determine task readiness.
- Identify warnings and blockers.

Evaluation statuses:

```text
passed
passed_with_warnings
failed
not_evaluated
```

### 7.16 Integration

File: `agentorganism/integration.py`

Responsibilities:

- Combine assignment outputs.
- Preserve agent provenance.
- Detect conflicting outputs.
- Generate `integration-summary.md`.

### 7.17 AgentMitosis Adapter

File: `agentorganism/mitosis_adapter.py`

Responsibilities:

- Provide a stable boundary to AgentMitosis.
- Support fake adapter for tests.
- Support real local adapter for CLI usage.

Interface:

```python
class MitosisAdapter:
    def inspect(self, workspace: Path) -> ManifestRef:
        ...

    def clone(self, source: Path, name: str, specialization: str | None) -> CloneRef:
        ...

    def evaluate(self, clone: Path, commands: list[str] | None = None) -> EvaluationRef:
        ...

    def lineage(self) -> LineageSnapshot:
        ...
```

Real adapter options:

1. Import AgentMitosis Python modules directly when installed.
2. Invoke `python -m agentmitosis` as a subprocess if only CLI is available.

MVP should support direct import first, with subprocess support as a later extension.

## 8. Data Models

MVP should use dataclasses plus explicit `to_dict` and `from_dict` helpers, consistent with AgentMitosis.

### 8.1 OrganismConfig

```python
@dataclass
class OrganismConfig:
    schema_version: str
    organism_id: str
    root: str
    created_at: str
    updated_at: str
    stem_agent_id: str
    agentmitosis_mode: str
    agentmitosis_path: str | None
```

### 8.2 StemSelfModel

```python
@dataclass
class StemSelfModel:
    schema_version: str
    stem_agent_id: str
    created_at: str
    updated_at: str
    capabilities: list[str]
    limitations: list[str]
    known_roles: list[str]
    known_organs: list[str]
    authority: list[str]
    agentmitosis_available: bool
    evidence: list[str]
```

### 8.3 CapabilityContract

```python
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
    lineage_ref: str | None
```

### 8.4 AgentRecord

```python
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
    last_evaluation: EvaluationRef | None
    lineage: LineageRef | None
```

### 8.5 TaskRecord

```python
@dataclass
class TaskRecord:
    task_id: str
    user_request: str
    workspace: str
    status: str
    created_at: str
    updated_at: str
    required_capabilities: list[str]
    risk_level: str
    plan_path: str | None
    routing_path: str | None
    summary_path: str | None
```

### 8.6 TaskPlan

```python
@dataclass
class TaskPlan:
    task_id: str
    workflow_type: str
    required_roles: list[str]
    required_capabilities: list[str]
    steps: list[WorkflowStep]
    evaluation_criteria: list[str]
    integration_strategy: str
```

### 8.7 RoutingDecision

```python
@dataclass
class RoutingDecision:
    task_id: str
    created_at: str
    required_capabilities: list[str]
    selected_agents: list[str]
    missing_capabilities: list[str]
    differentiation_requests: list[DifferentiationRequest]
    rejected_candidates: list[CandidateRejection]
    rationale: list[str]
```

### 8.8 AssignmentRecord

```python
@dataclass
class AssignmentRecord:
    assignment_id: str
    task_id: str
    agent_id: str
    role: str
    status: str
    instructions: str
    input_paths: list[str]
    output_dir: str
    created_at: str
    updated_at: str
    result_path: str | None
```

### 8.9 AssignmentOutput

```python
@dataclass
class AssignmentOutput:
    assignment_id: str
    agent_id: str
    role: str
    status: str
    findings: list[Finding]
    artifacts: list[str]
    warnings: list[str]
    limitations: list[str]
```

### 8.10 EvaluationResult

```python
@dataclass
class EvaluationResult:
    subject_id: str
    subject_type: str
    status: str
    started_at: str
    completed_at: str
    checks: list[CheckResult]
    warnings: list[str]
    evidence: list[str]
```

## 9. JSON Schema Sketches

### 9.1 `registry/agents.json`

```json
{
  "schema_version": "0.1",
  "updated_at": "2026-07-08T00:00:00Z",
  "agents": [
    {
      "agent_id": "documentation-agent-01",
      "role": "documentation",
      "workspace": "agents/documentation-agent-01",
      "generation": 1,
      "parent_agent_id": "stem-agent",
      "health": "ready",
      "load": 0.0,
      "contract": {
        "capabilities": ["repository_summarization", "document_generation"],
        "limitations": ["cannot prove code correctness"],
        "readiness": "ready",
        "confidence": 0.82
      },
      "lineage": {
        "agentmitosis_clone_id": "documentation-agent-01",
        "agentmitosis_lineage_path": ".agentmitosis/lineage/lineage.json"
      }
    }
  ]
}
```

### 9.2 `tasks/<task-id>/task.json`

```json
{
  "schema_version": "0.1",
  "task_id": "task-20260708-000001",
  "user_request": "Review this repository",
  "workspace": ".",
  "status": "submitted",
  "required_capabilities": [],
  "risk_level": "medium",
  "created_at": "2026-07-08T00:00:00Z",
  "updated_at": "2026-07-08T00:00:00Z"
}
```

### 9.3 `tasks/<task-id>/routing.json`

```json
{
  "schema_version": "0.1",
  "task_id": "task-20260708-000001",
  "selected_agents": ["documentation-agent-01", "testing-agent-01"],
  "missing_capabilities": ["secret_pattern_scanning"],
  "differentiation_requests": [
    {
      "role": "security",
      "reason": "quality-review requires security checks"
    }
  ],
  "rationale": [
    "documentation-agent-01 selected because it matches repository_summarization and is ready"
  ]
}
```

## 10. State Machines

### 10.1 Agent Health

```mermaid
stateDiagram-v2
    [*] --> ready
    ready --> busy
    busy --> ready
    busy --> failed
    ready --> stale
    stale --> ready
    stale --> quarantined
    failed --> quarantined
    quarantined --> ready
    ready --> retired
    failed --> retired
    quarantined --> retired
```

### 10.2 Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> submitted
    submitted --> planned
    planned --> routing
    routing --> running
    routing --> blocked
    running --> evaluating
    evaluating --> integrating
    integrating --> completed
    running --> failed
    evaluating --> failed
    integrating --> failed
    blocked --> planned
    completed --> [*]
    failed --> [*]
```

### 10.3 Differentiation Lifecycle

```mermaid
stateDiagram-v2
    [*] --> requested
    requested --> cloning
    cloning --> evaluating
    evaluating --> registering
    registering --> registered
    cloning --> failed
    evaluating --> rejected
    registering --> failed
    registered --> [*]
    rejected --> [*]
    failed --> [*]
```

## 11. Command Flows

### 11.1 `init`

Command:

```bash
python -m agentorganism init --workspace .
```

Flow:

1. Resolve workspace.
2. Create `.agentorganism/`.
3. Write `organism.json`.
4. Write default `governance.json`.
5. Write empty `registry/agents.json`.
6. Write default `registry/tissues.json`.
7. Write default `registry/organs.json`.
8. Generate initial self-model.
9. Print status summary.

### 11.2 `self-model`

Command:

```bash
python -m agentorganism self-model --workspace .
```

Flow:

1. Load organism config.
2. Detect AgentMitosis availability.
3. Detect built-in roles and organs.
4. Build structured capabilities and limitations.
5. Write `stem.self-model.json`.
6. Print concise model summary.

### 11.3 `differentiate`

Command:

```bash
python -m agentorganism differentiate --role documentation
```

Flow:

1. Load governance policy.
2. Verify caller authority is stem agent.
3. Resolve role template.
4. Create differentiation request.
5. Mark request `cloning`.
6. Call `MitosisAdapter.clone`.
7. Mark request `evaluating`.
8. Call `MitosisAdapter.evaluate`.
9. If readiness passes, create capability contract.
10. Register agent.
11. If readiness fails, record rejected attempt.
12. Print result with lineage reference.

### 11.4 `agents`

Command:

```bash
python -m agentorganism agents
```

Flow:

1. Load registry.
2. Filter by optional role or health.
3. Print table with ID, role, health, readiness, load, and limitations count.

### 11.5 `status`

Command:

```bash
python -m agentorganism status
```

Flow:

1. Load organism config.
2. Load registry.
3. Load active task summaries.
4. Compute health summary.
5. Print ready, busy, failed, stale, quarantined, and active task counts.

### 11.6 `task submit`

Command:

```bash
python -m agentorganism task submit "Add regression tests for parser"
```

Flow:

1. Create task ID.
2. Infer preliminary required capabilities.
3. Write task record with `submitted` status.
4. Print task ID.

### 11.7 `task plan`

Command:

```bash
python -m agentorganism task plan <task-id>
```

Flow:

1. Load task.
2. Infer workflow type.
3. Build task plan.
4. Write `plan.json`.
5. Update task status to `planned`.
6. Print required roles and capabilities.

### 11.8 `task run`

Command:

```bash
python -m agentorganism task run <task-id>
```

Flow:

1. Load task and plan, creating plan if absent.
2. Update task status to `routing`.
3. Run router.
4. If missing capabilities require differentiation, create agents or block based on policy.
5. Write routing decision.
6. Create assignment records.
7. Update task status to `running`.
8. Mark selected agents `busy`.
9. Execute assignments.
10. Mark assignments `evaluating`.
11. Evaluate assignment outputs.
12. Mark agents back to `ready`, `degraded`, or `failed`.
13. Update task status to `integrating`.
14. Generate integration summary.
15. Update memory.
16. Update task status to `completed` or `failed`.

### 11.9 `organ run quality-review`

Command:

```bash
python -m agentorganism organ run quality-review --workspace .
```

Flow:

1. Create task with workflow type `quality-review`.
2. Required roles: documentation, testing, security.
3. Route to registered agents or differentiate missing roles if policy allows.
4. Run assignments.
5. Write integrated review.
6. Print report path and readiness.

## 12. Routing Design

### 12.1 Capability Inference

MVP uses keyword and workflow rules.

Examples:

| Input | Capabilities |
| --- | --- |
| "documentation", "README", "BRD", "design" | `repository_summarization`, `document_generation` |
| "test", "pytest", "coverage", "regression" | `test_discovery`, `test_execution` |
| "security", "secret", "unsafe", "risk" | `secret_pattern_scanning`, `unsafe_command_review` |
| "release", "changelog", "version" | `release_readiness`, `changelog_preparation` |
| `quality-review` organ | documentation + testing + security capabilities |

### 12.2 Candidate Filtering

An agent is eligible only if:

- health is `ready` or acceptable `degraded`
- readiness is not `failed`
- required capabilities match at least one contract capability
- limitations do not explicitly conflict
- load is below policy threshold

### 12.3 Scoring

Example scoring:

```text
score =
  capability_match_count * 10
  + role_match * 5
  + readiness_bonus
  + prior_success_bonus
  - load_penalty
  - stale_penalty
  - warning_penalty
```

The route artifact records both selected and rejected candidates.

## 13. Workflow Execution Design

MVP assignment executors should be deterministic and artifact-producing.

### 13.1 Documentation Assignment

Inputs:

- workspace path
- task request

Output:

- repository summary
- notable docs
- missing docs warnings
- architecture notes based on file inventory

MVP implementation can scan files and produce a Markdown summary.

### 13.2 Testing Assignment

Inputs:

- workspace path

Output:

- detected test files
- likely test command
- pass/fail if command is configured and allowed
- test gap warning if no tests exist

### 13.3 Security Assignment

Inputs:

- workspace path

Output:

- secret-like filenames
- unsafe script patterns
- risky config notes
- warnings with file paths

### 13.4 Release Assignment

Inputs:

- workspace path

Output:

- version file detection
- changelog detection
- package config detection
- release checklist

## 14. Evaluation Design

Evaluation happens after assignment output is produced.

Assignment evaluation checks:

- output file exists
- output JSON parses
- required sections are present
- warnings are allowed but recorded
- failed command result marks assignment failed

Workflow evaluation checks:

- all required roles produced outputs
- no required assignment failed
- conflicts are identified
- integration summary exists
- task readiness is evidence-based

Workflow readiness:

```text
ready
ready_with_warnings
failed
blocked
not_evaluated
```

## 15. Integration Summary Design

`integration-summary.md` should include:

- task ID
- request
- workflow type
- selected agents
- readiness
- findings grouped by role
- warnings
- limitations
- conflicts
- evidence paths

Every finding must preserve:

- `agent_id`
- `role`
- `assignment_id`
- source artifact path

## 16. Governance Design

Default governance:

```json
{
  "schema_version": "0.1",
  "clone_creation": {
    "allowed_callers": ["stem-agent"],
    "max_generation": 2,
    "require_evaluation_before_registration": true
  },
  "commands": {
    "allowed": ["python -m pytest", "python -m compileall"],
    "forbidden_patterns": ["rm ", "del ", "format ", "git reset --hard"]
  },
  "writes": {
    "allowed_roots": [".agentorganism/tasks"],
    "shared_workspace_writes": false
  },
  "health": {
    "quarantine_after_failures": 2,
    "stale_after_days": 14
  }
}
```

Governance is checked before:

- differentiation
- command execution
- assignment output writes
- registration
- health recovery

## 17. AgentMitosis Integration Design

### 17.1 Fake Adapter

Used in unit and integration tests.

Capabilities:

- returns deterministic manifest refs
- returns deterministic clone refs
- returns configurable evaluation readiness
- records calls for assertions

### 17.2 Real Adapter

Used in manual validation and real local runs.

Direct import flow:

```python
from agentmitosis.cloning import materialize_clone
from agentmitosis.evaluation import evaluate_clone
from agentmitosis.inspector import inspect_workspace
```

The adapter should translate AgentMitosis objects into AgentOrganism refs, not leak all internal models into the organism layer.

### 17.3 Registration Policy

An AgentMitosis clone can be registered only if:

- clone workspace exists
- clone metadata exists
- evaluation readiness is `ready` or policy-accepted `ready_with_warnings`
- lineage reference is available
- role capability contract validates

Failed clones are recorded as differentiation attempts but not registered as ready agents.

## 18. Concurrency And Visibility

MVP does not need a full scheduler, but it must avoid misleading status.

Rules:

- Before long-running work, write transitional state.
- Registry writes are atomic.
- Task writes are atomic.
- Assignment writes are atomic.
- `status` reads should tolerate missing optional files and partially completed workflows.
- Failed writes should leave prior valid JSON intact.

Examples:

- Before an assignment executes, agent health becomes `busy`.
- Before evaluation runs, assignment status becomes `evaluating`.
- Before integration runs, task status becomes `integrating`.

This directly applies the AgentMitosis lesson from stale lineage during parallel evaluation reads.

## 19. Error Handling

Error categories:

| Error | Example | Handling |
| --- | --- | --- |
| Validation | unknown role | print error, exit 1 |
| Governance | forbidden command | record denial, exit 3 |
| Capability | no eligible agent | block task or request differentiation |
| Adapter | AgentMitosis unavailable | record blocked differentiation |
| Execution | assignment fails | mark assignment failed, update health |
| Persistence | JSON write fails | keep prior file, surface error |

Error artifacts should include:

- timestamp
- command or workflow step
- message
- affected task or agent
- recovery suggestion where deterministic

## 20. Testing Strategy

### 20.1 Unit Tests

- dataclass serialization round trips
- stable JSON output
- atomic write preserves prior file on failure
- path normalization
- self-model includes AgentMitosis availability
- role templates produce valid contracts
- duplicate agent rejection
- health transitions
- governance command allow/deny
- task ID generation
- routing score calculation
- limitation conflict disqualification
- memory update rules

### 20.2 Integration Tests

- `init` creates artifact tree
- `self-model` writes expected fields
- `differentiate --role documentation` with fake adapter registers agent
- failed fake adapter evaluation prevents registration
- `agents` lists registered agents
- `task submit` writes task record
- `task plan` writes plan
- `task run` writes routing, assignments, outputs, evaluations, integration summary
- `status` handles empty and populated organism

### 20.3 Scenario Tests

Scenario fixtures:

```text
tests/fixtures/sample_python_project/
tests/fixtures/no_tests_project/
tests/fixtures/broken_project/
tests/fixtures/release_project/
```

Scenarios:

- repository quality review
- test gap response
- documentation differentiation
- failed agent quarantine
- release preparation
- parallel visibility

### 20.4 Real-World Manual Tests

Manual repositories:

- `C:\Users\Amitabh\projects\AgentMitosis`
- `C:\Users\Amitabh\projects\AgentMitosis`
- a small intentionally broken repo

Manual command sequence:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism organ run quality-review --workspace .
python -m agentorganism status
```

## 21. MVP Implementation Plan

### Milestone 1: Skeleton And Storage

- Create repo and package.
- Add docs.
- Add `pyproject.toml`.
- Implement models.
- Implement JSON I/O.
- Implement path helpers.
- Add tests.

### Milestone 2: Initialization And Self-Model

- Implement `init`.
- Implement `self-model`.
- Implement default governance.
- Implement default roles.
- Add CLI tests.

### Milestone 3: Registry And Health

- Implement agent registry.
- Implement capability contract validation.
- Implement health transitions.
- Implement `agents` and `status`.
- Add tests.

### Milestone 4: AgentMitosis Adapter And Differentiation

- Implement adapter interface.
- Implement fake adapter.
- Implement real adapter.
- Implement `differentiate`.
- Register only evaluated clones.
- Add tests.

### Milestone 5: Tasks And Routing

- Implement task submission.
- Implement deterministic capability inference.
- Implement task planning.
- Implement routing.
- Add tests.

### Milestone 6: Workflow And Organs

- Implement assignments.
- Implement built-in deterministic executors.
- Implement quality-review organ.
- Implement integration summary.
- Add scenario tests.

### Milestone 7: Real-World Validation

- Run against AgentMitosis.
- Run against AgentMitosis.
- Fix artifact, routing, and status issues.
- Update docs to match actual behavior.

## 22. Open Technical Decisions

- Should workflow organ definitions be JSON, YAML, or Python dictionaries for MVP?
- Should real AgentMitosis integration use import-only, CLI-only, or both?
- Should `ready_with_warnings` clones be registered by default?
- How should manual user approvals be represented in a local CLI?
- Should assignment executors ever modify the target workspace in MVP, or only write reports?
- How should future Codex thread IDs be represented in assignment records?

## 23. Recommended Initial Choices

- Repo folder: `AgentOrganism`
- Python package: `agentorganism`
- CLI: `argparse`
- Runtime dependencies: Python standard library only
- Test dependency: `pytest`
- Artifact dir: `.agentorganism`
- Workflow definitions: Python dictionaries for MVP, exportable to JSON later
- AgentMitosis integration: direct import first, fake adapter in tests
- First organ: `quality-review`
- First roles: `documentation`, `testing`, `security`
- Assignment execution: report-only MVP, no target workspace edits
- Registration policy: accept `ready`; accept `ready_with_warnings` only when role policy allows

## 24. First Demo Target

The first end-to-end demo should run:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism differentiate --role security
python -m agentorganism organ run quality-review --workspace C:\Users\Amitabh\projects\AgentMitosis
python -m agentorganism status
```

Expected result:

- stem self-model exists
- three specialized agents are registered with lineage references
- quality-review task has routing, assignment, evaluation, and integration artifacts
- integrated report includes documentation, testing, and security findings
- status shows ready agents and completed task
