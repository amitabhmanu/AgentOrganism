# AgentOrganism Business Requirements Document

## 1. Executive Summary

AgentOrganism is a lineage-aware orchestration system for differentiated agent networks. It starts from the idea of a stem agent: an agent that can model its own capabilities and limitations, use AgentMitosis to create specialized clones, and coordinate those clones into an organism-like operating system for software work.

AgentMitosis provides the cloning, specialization, evaluation, encoding, and lineage substrate. AgentOrganism sits above it. It decides when specialization is needed, selects or creates the right agent for a task, routes work to specialized agents, monitors their health, evaluates their outputs, and records performance evidence over time.

The product goal is not to simulate biology for its own sake. The biology metaphor is a design language for practical machinery:

- stem agent: root coordinator with self-modeling and differentiation authority
- differentiated agents: specialized clones with explicit capability contracts
- tissue: group of agents serving one functional area
- organ: coordinated workflow composed of multiple tissues
- organism: the whole network, including routing, memory, governance, and feedback

The first version should be local-first, CLI-driven, testable, and capable of running realistic software-workflow scenarios on local repositories.

## 2. Background And Context

AgentMitosis proved the lower-level lifecycle:

```text
inspect -> encode -> clone -> evaluate -> lineage
```

It also established several important principles:

- cloning is based on explicit manifests, not magic reconstruction
- DNA is an optional metaphorical codec, not the source of truth
- lineage is essential for trust
- evaluation is part of clone readiness
- transitional lifecycle states matter for parallel visibility
- local-first design keeps the core understandable and testable

AgentOrganism extends those ideas from single-clone lifecycle management to population-level coordination.

The new lifecycle becomes:

```text
sense -> model -> differentiate -> route -> execute -> evaluate -> integrate -> remember
```

Where AgentMitosis owns differentiation mechanics, and AgentOrganism owns orchestration around them.

## 3. Product Vision

AgentOrganism should allow a user to point a stem agent at a real project and ask for a meaningful outcome, such as:

- understand this repository and identify risks
- add tests for this feature
- prepare a release
- improve documentation
- review a UI implementation
- diagnose a failing build
- plan a migration

The stem agent should inspect the situation, determine which capabilities are required, create or reuse specialized agents, coordinate their work, compare their outputs, and return a coherent result with evidence.

The system should feel less like running one large agent and more like operating a small, accountable team whose members know their roles, limits, current health, and ancestry.

## 4. Goals

- Provide a separate repository named `AgentOrganism`.
- Depend on AgentMitosis for clone creation, specialization, evaluation, and lineage records.
- Introduce a stem-agent model that can describe its capabilities, limitations, authority, and specialization options.
- Coordinate a population of specialized agents using capability contracts.
- Route tasks to existing agents or request new specialized clones when needed.
- Group agents into tissues and higher-order workflow organs.
- Track health, readiness, workload, performance, and lineage for every agent.
- Evaluate both individual agent outputs and multi-agent workflow outcomes.
- Support real-world local repository workflows in the MVP.
- Keep the initial implementation local-first and deterministic where possible.

## 5. Non-Goals

- Do not claim biological consciousness or true self-awareness.
- Do not build an unrestricted autonomous system that can mutate itself without governance.
- Do not replace AgentMitosis cloning functionality.
- Do not require distributed infrastructure for the MVP.
- Do not require external LLM calls for the deterministic core.
- Do not automatically install dependencies or execute unsafe commands without explicit configuration.
- Do not allow agents to silently overwrite each other's work.
- Do not optimize for massive multi-node scale in the first release.

## 6. Target Users

- Developers building agentic software engineering workflows.
- Researchers exploring self-modeling and specialization in agent systems.
- Teams that want auditable multi-agent coordination over local repositories.
- Maintainers who want repeatable documentation, testing, review, and release workflows.
- Agent framework builders who need a practical organism-level reference architecture.

## 7. Definitions

| Term | Meaning |
| --- | --- |
| Stem agent | The root agent that models itself, identifies needed capabilities, and coordinates specialization. |
| Specialized agent | A clone with a specific role, capability contract, constraints, and evaluation evidence. |
| Capability contract | A machine-readable declaration of what an agent can do, cannot do, needs, and can produce. |
| Limitation profile | A structured statement of missing tools, weak domains, unsupported tasks, and safety constraints. |
| Tissue | A group of related specialized agents, such as testing tissue or documentation tissue. |
| Organ | A multi-step workflow composed of one or more tissues, such as release preparation. |
| Organism | The full agent population plus routing, health, memory, governance, and coordination. |
| Differentiation | Creating or configuring a specialized agent from the stem agent through AgentMitosis. |
| Homeostasis | Maintaining usable system health by monitoring load, readiness, failures, and drift. |

## 8. Core Product Concept

AgentOrganism should maintain an organism registry that describes every known agent:

```json
{
  "agent_id": "testing-agent-01",
  "role": "testing",
  "lineage": {
    "parent_agent_id": "stem-agent",
    "generation": 1,
    "agentmitosis_clone_id": "testing-agent-01"
  },
  "capabilities": ["pytest", "test_discovery", "fixture_generation"],
  "limitations": ["browser UI validation requires frontend agent"],
  "health": "ready",
  "load": 0.0,
  "last_evaluation": {
    "readiness": "ready",
    "evidence": ["unit workflow passed"]
  }
}
```

The stem agent should use that registry to answer three central questions:

1. Do I already have an agent that can handle this task?
2. If not, can I create a specialized clone for it?
3. Once agents produce outputs, how do I evaluate and integrate their work?

## 9. Desired Capabilities

### 9.1 Stem Agent Self-Modeling

The system shall maintain a stem self-model that includes:

- identity and version
- available tools
- available AgentMitosis integration
- known specialization packs
- base capabilities
- known limitations
- authority boundaries
- evaluation history
- allowed and disallowed operations

The stem agent should be able to explain:

- what it can do now
- what it cannot do yet
- what specialized agents it can create
- what evidence supports its claims
- what workflow would be safer with additional specialization

### 9.2 Capability Contracts

Each specialized agent shall expose a capability contract.

Minimum contract fields:

- `agent_id`
- `role`
- `description`
- `capabilities`
- `limitations`
- `inputs_supported`
- `outputs_produced`
- `tools_required`
- `commands_allowed`
- `commands_forbidden`
- `evaluation_commands`
- `readiness`
- `confidence`
- `lineage_ref`

Capability contracts should be reviewable as JSON and Markdown.

### 9.3 Limitation Awareness

Agents shall not only declare capabilities. They shall also declare:

- unsupported task types
- missing tools
- required user approvals
- risky assumptions
- stale evaluation evidence
- maximum recommended scope
- dependencies on other agents

The router shall use limitation profiles when assigning work.

### 9.4 Differentiation Through AgentMitosis

AgentOrganism shall call AgentMitosis when a new specialized clone is needed.

Differentiation requirements:

- select a specialization pack or compose a new one
- request AgentMitosis clone creation
- run AgentMitosis evaluation
- import AgentMitosis lineage metadata
- register the clone as an organism member
- reject or quarantine clones that fail readiness checks

AgentOrganism should not duplicate AgentMitosis internals.

### 9.5 Agent Registry

The system shall maintain a durable local registry of agents.

Registry responsibilities:

- list available agents
- store capability contracts
- store health status
- store load and assignment state
- store lineage references
- store last evaluation result
- support lookup by role, capability, and readiness

MVP storage can be JSON files under `.agentorganism/`.

### 9.6 Task Intake And Decomposition

The system shall accept a task request and convert it into a structured task plan.

Task plan fields:

- task id
- user request
- workspace
- desired outcome
- required capabilities
- risk level
- candidate agents
- execution steps
- evaluation criteria
- integration strategy

For the MVP, task decomposition can use rule-based templates for known workflow types.

### 9.7 Routing And Delegation

The router shall assign work to agents based on:

- capability match
- limitation compatibility
- readiness
- current load
- lineage and specialization provenance
- previous performance
- task risk

Routing outcomes:

- assign to existing agent
- create specialized clone
- ask for missing configuration
- reject unsafe task
- split across multiple agents

### 9.8 Tissue And Organ Modeling

The system shall support grouping agents into tissues.

Example tissues:

- documentation tissue
- testing tissue
- security tissue
- frontend tissue
- release tissue
- research tissue
- repair tissue

The system shall support workflow organs composed from tissues.

Example organs:

- repository diagnosis organ
- feature delivery organ
- release preparation organ
- quality review organ
- incident repair organ

MVP may model tissues and organs as static JSON/YAML workflow definitions.

### 9.9 Workflow Execution

AgentOrganism shall execute a workflow by:

1. creating a task record
2. selecting agents
3. generating per-agent assignments
4. running agent work units
5. collecting outputs
6. evaluating outputs
7. integrating results
8. updating memory and health

The first implementation may simulate agent work units using local commands, generated task envelopes, and deterministic artifact checks. Later versions can integrate Codex thread delegation or other agent runtimes.

### 9.10 Evaluation And Evidence

Evaluation shall happen at multiple levels:

- agent readiness evaluation
- task output evaluation
- workflow outcome evaluation
- organism health evaluation

Evidence should include:

- command results
- file diffs or produced artifacts
- static checks
- review findings
- timestamps
- responsible agent IDs
- limitations and warnings

### 9.11 Homeostasis And Health

The organism shall monitor:

- ready agents
- busy agents
- failed agents
- stale agents
- quarantined agents
- task backlog
- repeated failure patterns
- capability gaps

Health statuses:

```text
ready
busy
degraded
stale
failed
quarantined
retired
```

### 9.12 Memory

The system shall maintain local memory for:

- completed tasks
- agent performance
- capability gaps
- successful routing decisions
- failed routing decisions
- specialization usage
- evaluation history

MVP memory should be structured JSON, not a vector database.

### 9.13 Governance

AgentOrganism shall enforce governance rules:

- which agents may create clones
- which tasks require user approval
- which commands may be run
- which paths may be written
- which agents may modify shared artifacts
- when an agent must be quarantined
- when stale evaluations require re-testing

Governance must be explicit and testable.

### 9.14 Conflict Handling

When multiple agents produce conflicting outputs, the system shall:

- identify the conflict
- preserve both outputs
- attach agent provenance
- route to an evaluator or reviewer agent
- request user decision when necessary

MVP can implement conflict detection for file-level output collisions and incompatible readiness results.

### 9.15 Observability

The system shall write traceable artifacts for every run:

- task plan
- routing decision
- agent assignments
- agent outputs
- evaluation results
- integration summary
- registry updates

The CLI shall provide concise summaries and paths to detailed artifacts.

## 10. Primary User Journeys

### 10.1 Bootstrap An Organism

As a developer, I want to initialize AgentOrganism in a workspace so that I can create a stem registry and connect it to AgentMitosis.

Expected flow:

```text
agentorganism init
agentorganism self-model
agentorganism status
```

Expected artifacts:

```text
.agentorganism/
  organism.json
  stem.self-model.json
  registry/agents.json
  governance.json
```

### 10.2 Create A Specialized Agent

As a developer, I want to create a testing agent from the stem agent so that testing work can be delegated to a specialized clone.

Expected flow:

```text
agentorganism differentiate --role testing
agentorganism agents
```

The system should call AgentMitosis, evaluate the clone, and register the clone only if it meets readiness policy.

### 10.3 Route A Task

As a developer, I want to submit a task and let the organism choose the right agent or agents.

Expected flow:

```text
agentorganism task submit "Add regression tests for the parser"
agentorganism task run <task-id>
agentorganism task show <task-id>
```

### 10.4 Run A Multi-Agent Quality Review

As a developer, I want documentation, testing, and security agents to review a repo and return one integrated report.

Expected output:

- per-agent findings
- evidence
- conflicts
- integrated recommendations
- readiness summary

### 10.5 Recover From A Failed Agent

As a developer, I want failed agents to be marked clearly and excluded from routing until re-evaluated.

Expected behavior:

- failed agent health becomes `failed` or `quarantined`
- router avoids the agent
- remediation task can be created
- successful re-evaluation returns the agent to `ready`

## 11. Functional Requirements

### 11.1 Initialization

- The system shall create `.agentorganism/`.
- The system shall create a stem self-model.
- The system shall create an agent registry.
- The system shall create default governance rules.
- The system shall detect or configure the AgentMitosis project/package path.

### 11.2 Self-Model Generation

- The system shall inspect the current stem environment.
- The system shall identify AgentMitosis availability.
- The system shall list known specialization packs.
- The system shall record base capabilities and limitations.
- The system shall write a self-model artifact.

### 11.3 Agent Registration

- The system shall register specialized agents.
- The system shall validate capability contracts.
- The system shall import lineage references from AgentMitosis metadata.
- The system shall reject duplicate agent IDs.
- The system shall support unregistering or retiring agents without deleting their workspaces.

### 11.4 Differentiation

- The system shall create specialized agents through AgentMitosis.
- The system shall pass role and specialization intent to AgentMitosis.
- The system shall evaluate clones before registration.
- The system shall record failed differentiation attempts.
- The system shall prevent uncontrolled recursive clone creation.

### 11.5 Routing

- The system shall infer required capabilities from a task.
- The system shall rank candidate agents.
- The system shall account for readiness, limitations, and workload.
- The system shall explain routing decisions.
- The system shall support manual override.

### 11.6 Workflow Execution

- The system shall create task records.
- The system shall create assignment records.
- The system shall run or simulate assignments.
- The system shall collect outputs in a task artifact directory.
- The system shall update agent load and health.
- The system shall write an integration summary.

### 11.7 Evaluation

- The system shall evaluate single-agent assignments.
- The system shall evaluate integrated workflow outputs.
- The system shall record pass/fail/warning evidence.
- The system shall downgrade health for repeated failures.
- The system shall support task-specific evaluation criteria.

### 11.8 Memory And Learning

- The system shall record task outcomes.
- The system shall record agent performance statistics.
- The system shall identify capability gaps.
- The system shall recommend future specializations based on repeated gaps.
- The MVP shall avoid opaque learning; all memory updates shall be inspectable.

### 11.9 CLI

Initial CLI commands:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role testing
python -m agentorganism agents
python -m agentorganism status
python -m agentorganism task submit "..."
python -m agentorganism task plan <task-id>
python -m agentorganism task run <task-id>
python -m agentorganism task show <task-id>
python -m agentorganism tissue list
python -m agentorganism organ run quality-review --workspace .
```

## 12. Non-Functional Requirements

### 12.1 Reliability

- Registry writes must be atomic.
- Task records must survive partial workflow failures.
- Failed agents must not be routed accidentally.
- Routing decisions must be reproducible for the same registry and task input.
- Sequential and parallel reads of registry state must be coherent.

### 12.2 Safety

- Only the stem agent may create clones by default.
- Clone creation must go through AgentMitosis.
- Agents may only write to their assignment workspace or declared output directory.
- Shared workspace writes require explicit policy.
- Dangerous commands must be blocked by default.
- Secret files must not be copied into task artifacts.

### 12.3 Transparency

- Every routing decision must include a reason.
- Every output must include responsible agent provenance.
- Every health transition must include evidence.
- Every specialization must point back to AgentMitosis lineage.

### 12.4 Extensibility

- New roles must be addable through specialization packs.
- New tissues must be addable through config files.
- New organs must be addable through workflow definitions.
- AgentMitosis should remain replaceable behind an adapter if needed.

### 12.5 Portability

- MVP should run on Windows, macOS, and Linux.
- MVP should use Python standard library plus pytest for tests where practical.
- Paths in artifacts should use normalized slash-separated paths.

### 12.6 Performance

- Registry and routing operations should be fast for dozens of agents.
- Local workflow execution should make agent state visible quickly.
- Long-running evaluations should mark agents and tasks as busy or evaluating before command execution.

## 13. Integration With AgentMitosis

AgentOrganism shall use AgentMitosis as a dependency rather than reimplementing it.

Required integration points:

- inspect stem or clone workspace
- create specialized clone
- evaluate clone readiness
- read clone metadata
- read lineage store
- optionally read encoded artifacts

Expected adapter interface:

```python
class MitosisAdapter:
    def inspect(self, workspace: Path) -> ManifestRef: ...
    def clone(self, source: Path, name: str, specialization: str | None) -> CloneRef: ...
    def evaluate(self, clone: Path, commands: list[str] | None = None) -> EvaluationRef: ...
    def lineage(self) -> LineageSnapshot: ...
```

The adapter should allow tests to use a fake AgentMitosis implementation.

## 14. Data Artifacts

Proposed artifact layout:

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
      evaluations/
      integration-summary.md
  memory/
    performance.json
    capability-gaps.json
  runs/
    <run-id>.json
```

## 15. MVP Scope

The MVP shall include:

- new Python package `agentorganism`
- local CLI using `argparse`
- `.agentorganism` artifact directory
- stem self-model generation
- JSON-backed agent registry
- AgentMitosis adapter interface
- fake AgentMitosis adapter for tests
- real AgentMitosis adapter for local usage
- capability contracts
- basic role definitions for documentation, testing, security, and release
- deterministic task capability inference for common software tasks
- routing to registered agents
- differentiation request through AgentMitosis
- task records and assignment records
- simple workflow execution with artifact outputs
- health state transitions
- integrated report generation
- real-world scenario tests

The MVP shall not include:

- web UI
- database server
- vector memory
- remote execution
- automatic dependency installation
- unrestricted recursive clone creation
- concurrent multi-process scheduling beyond safe registry reads/writes

## 16. Suggested Initial Roles

### 16.1 Documentation Agent

Capabilities:

- repository summarization
- README generation
- BRD and design document drafting
- architecture diagram drafting

Limitations:

- cannot prove code correctness
- requires reviewer for architectural claims

### 16.2 Testing Agent

Capabilities:

- test discovery
- pytest execution
- fixture recommendation
- regression test planning

Limitations:

- cannot safely edit production code unless granted
- browser validation requires frontend support

### 16.3 Security Agent

Capabilities:

- secret-pattern scanning
- unsafe command review
- dependency risk notes
- path safety review

Limitations:

- not a replacement for professional security audit
- no network vulnerability database in local MVP

### 16.4 Release Agent

Capabilities:

- changelog preparation
- version checklist
- packaging sanity checks
- release readiness summary

Limitations:

- cannot publish artifacts without explicit user approval

### 16.5 Frontend Agent

Capabilities:

- UI workflow review
- screenshot-based checks when tooling exists
- responsive layout checklist
- accessibility heuristic review

Limitations:

- needs browser automation dependency for full validation

## 17. Real-World Testing Strategy

Testing must prove that AgentOrganism works beyond toy fixtures.

### 17.1 Test Levels

| Level | Purpose |
| --- | --- |
| Unit | Validate models, registry, routing, health transitions, policy checks. |
| Integration | Validate CLI flows and AgentMitosis adapter behavior. |
| Scenario | Validate realistic multi-agent workflows on local repositories. |
| Regression | Preserve behavior for previously found coordination bugs. |
| Soak | Run repeated task routing and state updates to catch stale state or corruption. |

### 17.2 Unit Test Areas

- self-model serialization
- capability contract validation
- limitation matching
- registry add/update/list
- atomic registry writes
- duplicate agent rejection
- routing score calculation
- health status transitions
- governance policy decisions
- task plan creation
- assignment lifecycle
- fake AgentMitosis adapter behavior
- conflict detection

### 17.3 Integration Test Areas

- `init` creates expected artifact tree
- `self-model` writes capabilities and limitations
- `differentiate --role testing` calls adapter and registers agent
- failed differentiation does not register agent as ready
- `agents` displays registered agents
- `task submit` creates task record
- `task plan` infers required capabilities
- `task run` assigns work and writes outputs
- `status` summarizes organism health
- registry remains readable during long evaluation

### 17.4 Realistic Scenario Tests

#### Scenario A: Repository Quality Review

Input:

- a small but realistic Python repo with source, tests, docs, config, and one intentional issue

Expected flow:

- stem identifies documentation, testing, and security capabilities
- router selects or creates relevant agents
- documentation agent summarizes repo
- testing agent runs or plans tests
- security agent checks for risky files/patterns
- organism creates integrated review report

Success criteria:

- all assignments have agent provenance
- integrated report includes findings from multiple agents
- test evidence is recorded
- registry health remains coherent

#### Scenario B: Test Gap Response

Input:

- repo with source files but no tests

Expected flow:

- task asks for test readiness
- router detects testing capability need
- testing agent reports missing tests
- organism records capability/workflow gap
- recommended next action is generated

Success criteria:

- result is `ready_with_warnings` or equivalent, not false success
- memory records repeated test gap if scenario is rerun

#### Scenario C: Documentation Specialization

Input:

- stem has no documentation agent registered
- user asks for a BRD or architecture summary

Expected flow:

- router detects missing documentation capability
- stem differentiates documentation clone through AgentMitosis
- clone is evaluated
- clone is registered
- task is assigned

Success criteria:

- AgentMitosis lineage reference appears in registry
- failed evaluation prevents registration
- successful registration enables task routing

#### Scenario D: Failed Agent Quarantine

Input:

- registered testing agent whose evaluation command fails

Expected flow:

- organism marks agent as failed or quarantined
- router avoids it for new tasks
- status explains why

Success criteria:

- failed agent is not selected
- health transition evidence is stored

#### Scenario E: Release Preparation

Input:

- repo with version file, changelog, tests, and package config

Expected flow:

- release organ invokes testing, documentation, and release agents
- integrated output includes release checklist
- blocked items are clearly identified

Success criteria:

- no publishing occurs
- readiness is evidence-based
- outputs are stored under task artifacts

#### Scenario F: Parallel Visibility

Input:

- long-running evaluation or simulated busy assignment

Expected flow:

- user runs `status` while task is executing
- registry shows agent as busy/evaluating
- task record shows active assignment

Success criteria:

- no stale completed state is shown during active work
- JSON reads do not fail
- final state replaces transitional state cleanly

### 17.5 Real Repositories For Manual Validation

Manual validation should use:

- `AgentMitosis`
- `AgentMitosis`
- one small Python library fixture
- one documentation-heavy fixture
- one intentionally broken fixture

For each repository, run:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism organ run quality-review --workspace .
python -m agentorganism status
```

### 17.6 Acceptance Criteria For Real-World Tests

- Runs produce deterministic artifact structures.
- Failed commands are captured with stdout, stderr, exit code, and duration.
- Agents are not registered as ready without evaluation evidence.
- Task outputs include provenance.
- Integrated reports include warnings and limitations.
- Registry remains valid JSON after interrupted or failed workflows.
- Rerunning status after a failure gives a useful diagnosis.

## 18. Success Metrics

MVP success:

- A user can initialize an AgentOrganism workspace.
- A user can generate a stem self-model.
- A user can create at least one specialized agent through AgentMitosis.
- A user can submit a task and see a routing decision.
- A user can run a simple multi-agent workflow and receive integrated output.
- Agent health, lineage, and readiness are visible through CLI.
- Realistic scenario tests pass on at least two local repositories.

Quality metrics:

- unit and integration tests cover core models and workflows
- routing decisions are explainable
- registry writes are atomic
- no unsafe clone creation happens outside AgentMitosis
- failed agents are not routed
- task artifacts are inspectable without a server

## 19. Risks And Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Biology metaphor becomes vague | Confusing product scope | Map every metaphor to concrete artifacts and state transitions. |
| AgentOrganism duplicates AgentMitosis | Maintenance burden | Use an adapter boundary and keep cloning out of AgentOrganism. |
| Self-awareness is overclaimed | Trust and clarity issue | Call it operational self-modeling, capabilities, and limitations. |
| Routing picks weak agents | Poor outcomes | Require capability contracts, readiness evidence, and limitation checks. |
| Failed clones enter registry | Unsafe delegation | Register only after evaluation policy passes. |
| Registry gets stale during long tasks | Misleading status | Use transitional states and atomic writes. |
| Multi-agent outputs conflict | Bad integration | Preserve provenance and route conflicts to review. |
| MVP becomes too large | Slow delivery | Start with local CLI, JSON artifacts, fake adapter tests, and a few roles. |
| Real-world tests are flaky | Low confidence | Use deterministic local fixtures plus manual validation repos. |

## 20. Open Questions

- Should the first repo folder be `AgentOrganism` or lowercase `agentorganism`?
- Should the Python package be `agentorganism`?
- Should AgentMitosis be consumed as an editable local dependency first?
- Which role should be implemented first: documentation, testing, or security?
- Should task execution initially create artifacts only, or should specialized clones perform file edits?
- How much Codex thread delegation should be represented in MVP artifacts?
- Should workflow organs be JSON, YAML, or Python modules?

## 21. Recommended First Build

Start with a local Python CLI in a new sibling repository:

```text
C:\Users\Amitabh\projects\AgentOrganism
```

Initial package:

```text
agentorganism/
  __init__.py
  __main__.py
  cli.py
  models.py
  registry.py
  self_model.py
  routing.py
  tasks.py
  workflow.py
  health.py
  governance.py
  mitosis_adapter.py
tests/
  fixtures/
  test_agentorganism_*.py
docs/
  AGENTORGANISM_BRD.md
```

Recommended MVP sequence:

1. Create project skeleton and copy this BRD.
2. Implement models and atomic JSON storage.
3. Implement `init`, `self-model`, `agents`, and `status`.
4. Implement fake AgentMitosis adapter and tests.
5. Implement real AgentMitosis adapter.
6. Implement `differentiate --role documentation`.
7. Implement task submission and deterministic routing.
8. Implement a quality-review organ with documentation, testing, and security assignments.
9. Run realistic scenario tests against AgentMitosis.

The first working demo should show this:

```text
Stem agent self-models -> creates documentation/testing agents -> routes quality-review task -> returns integrated report with provenance, health, lineage, and evidence.
```
