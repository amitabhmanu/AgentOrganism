# AgentOrganism MVP Plan

## 1. Summary

Build AgentOrganism as a new sibling repository at:

```text
C:\Users\Amitabh\projects\AgentOrganism
```

AgentOrganism is the organism-level orchestration runtime that depends on AgentMitosis for cloning, specialization, clone evaluation, and lineage. The MVP is a local-first Python CLI with standard-library runtime dependencies and `pytest` for tests.

The first release supports:

```text
init -> self-model -> differentiate -> register -> route -> run quality-review -> status
```

The MVP should prove that a stem agent can model itself, create or register specialized agents, route work according to capabilities and limitations, execute a simple multi-agent workflow, and produce an integrated report with provenance and evidence.

## 2. MVP Goals

- Create a standalone `AgentOrganism` repository.
- Provide a Python package named `agentorganism`.
- Provide a CLI runnable through `python -m agentorganism`.
- Store local organism state under `.agentorganism/`.
- Generate a stem self-model.
- Maintain a JSON-backed agent registry.
- Define capability contracts for specialized agents.
- Integrate with AgentMitosis through an adapter.
- Use a fake AgentMitosis adapter in tests.
- Support differentiation for at least `documentation`, `testing`, and `security` roles.
- Route tasks to registered agents based on capability contracts.
- Run a deterministic `quality-review` organ.
- Track health, load, task status, assignments, evaluations, and memory.
- Validate against realistic local repositories.

## 3. MVP Non-Goals

- No web UI.
- No database server.
- No vector store.
- No network dependency.
- No automatic dependency installation.
- No unrestricted recursive clone creation.
- No autonomous edits to the target workspace.
- No real Codex thread delegation in the first release.
- No production scheduler or distributed worker system.

## 4. Initial Repository Structure

```text
AgentOrganism/
  pyproject.toml
  README.md
  docs/
    AGENTORGANISM_BRD.md
    AGENTORGANISM_SOLUTION_DESIGN.md
    AGENTORGANISM_MVP_PLAN.md
    AGENTORGANISM_SCHEMA_SPEC.md
    AGENTORGANISM_CLI_SPEC.md
    AGENTORGANISM_TEST_PLAN.md
    AGENTORGANISM_AGENTMITOSIS_INTEGRATION.md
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
      release_project/
    test_agentorganism_*.py
```

## 5. Implementation Milestones

### Milestone 1: Skeleton And Storage

Deliverables:

- project skeleton
- `pyproject.toml`
- package entry point
- atomic JSON read/write helper
- path normalization helper
- dataclass serialization helpers
- initial tests

Acceptance:

- `python -m agentorganism --help` works
- `python -m pytest` passes

### Milestone 2: Initialization And Self-Model

Deliverables:

- `init`
- `.agentorganism/` artifact tree
- default `organism.json`
- default `governance.json`
- empty registry files
- built-in roles and organs
- `self-model`

Acceptance:

- `init` creates the expected tree
- `self-model` writes capabilities, limitations, known roles, known organs, and AgentMitosis availability

### Milestone 3: Registry, Roles, And Health

Deliverables:

- role templates
- capability contract validation
- agent registry
- health transitions
- `agents`
- `status`

Acceptance:

- duplicate agent IDs are rejected
- failed/quarantined agents are not eligible for routing
- status handles empty and populated registries

### Milestone 4: AgentMitosis Adapter And Differentiation

Deliverables:

- `MitosisAdapter` interface
- fake adapter
- real local adapter
- differentiation lifecycle records
- `differentiate --role documentation`
- registration policy

Acceptance:

- fake adapter success registers agent
- fake adapter failure does not register a ready agent
- registered agents include lineage references

### Milestone 5: Tasks And Routing

Deliverables:

- `task submit`
- `task plan`
- deterministic capability inference
- routing scores
- missing capability handling
- routing decision artifacts

Acceptance:

- documentation requests route to documentation agents
- test requests route to testing agents
- failed/quarantined agents are skipped with rationale

### Milestone 6: Workflow Organs

Deliverables:

- assignment records
- deterministic documentation executor
- deterministic testing executor
- deterministic security executor
- quality-review organ
- assignment evaluation
- integration summary

Acceptance:

- `organ run quality-review --workspace .` writes task, routing, assignments, outputs, evaluations, and summary
- every finding includes agent provenance

### Milestone 7: Memory And Scenario Validation

Deliverables:

- performance memory
- capability gap memory
- routing history
- scenario fixtures
- manual validation scripts or documented commands

Acceptance:

- repeated missing-test scenario records a capability/workflow gap
- real-world validation passes against AgentMitosis

## 6. Required Built-In Roles

| Role | Required In MVP | Purpose |
| --- | --- | --- |
| documentation | yes | Summarize repositories and generate docs-oriented findings. |
| testing | yes | Detect tests, run allowed test commands, report gaps. |
| security | yes | Detect secret-like files and unsafe patterns. |
| release | optional | Prepare release-readiness checklists. |
| frontend | optional | Review UI workflows when frontend assets exist. |

## 7. Required Built-In Organ

### Quality Review

Required roles:

- documentation
- testing
- security

Outputs:

- repository summary
- testing status
- security warnings
- integrated readiness
- evidence paths
- limitations

## 8. Default Artifact Directory

```text
.agentorganism/
```

This directory is the local durable state for the organism. It must be safe to inspect by hand.

## 9. Default Safety Rules

- AgentOrganism writes only under `.agentorganism/` by default.
- Assignment outputs are report-only in the MVP.
- Differentiation must go through AgentMitosis.
- Failed differentiation attempts are recorded.
- Dangerous command patterns are denied.
- Registry and task writes are atomic.

## 10. Verification Commands

Primary:

```bash
python -m pytest
```

Focused:

```bash
python -m pytest tests/test_agentorganism_registry.py
python -m pytest tests/test_agentorganism_workflow.py
python -m pytest tests/test_agentorganism_scenarios.py
```

Manual smoke:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism differentiate --role security
python -m agentorganism organ run quality-review --workspace .
python -m agentorganism status
```

## 11. MVP Done Criteria

- All automated tests pass.
- CLI help works for all MVP commands.
- `init` and `self-model` work in a clean workspace.
- At least three specialized agents can be registered.
- Differentiation failure is handled without corrupting registry state.
- A quality-review organ can run on a realistic repository.
- Integrated report includes provenance and evidence.
- Status shows active, ready, failed, and quarantined states accurately.
- Docs match actual behavior.
