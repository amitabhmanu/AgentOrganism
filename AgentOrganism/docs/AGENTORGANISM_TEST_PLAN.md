# AgentOrganism Test Plan

## 1. Purpose

This document defines how AgentOrganism will be tested from unit behavior through real-world local repository scenarios.

The goal is to prove that AgentOrganism can coordinate specialized agents safely and observably, not merely create files.

## 2. Test Philosophy

- Use deterministic tests for core routing, state, and artifacts.
- Use a fake AgentMitosis adapter for most automated tests.
- Use the real AgentMitosis adapter in focused integration and manual tests.
- Treat registry visibility and transitional states as critical behavior.
- Test realistic workflows, not just toy model serialization.
- Preserve provenance in every output test.

## 3. Test Environments

Primary:

```text
Windows
Python 3.13
pytest
```

The implementation should remain portable to macOS and Linux by avoiding platform-specific assumptions.

## 4. Test Fixtures

Required fixtures:

```text
tests/fixtures/sample_python_project/
tests/fixtures/no_tests_project/
tests/fixtures/broken_project/
tests/fixtures/release_project/
```

### 4.1 `sample_python_project`

Contents:

- `pyproject.toml`
- `README.md`
- source package
- tests
- no secrets

Purpose:

- happy path quality review

### 4.2 `no_tests_project`

Contents:

- source package
- README
- no test directory

Purpose:

- test gap detection and memory update

### 4.3 `broken_project`

Contents:

- source package
- failing test
- suspicious script or config

Purpose:

- failed assignment evaluation and quarantine behavior

### 4.4 `release_project`

Contents:

- version file
- changelog
- package config
- tests

Purpose:

- release-readiness workflow once release role is implemented

## 5. Unit Tests

### 5.1 Models

Test:

- dataclass serialization round trips
- unknown optional fields are ignored or tolerated by readers
- required fields are validated
- enums reject invalid values
- confidence range validation

### 5.2 JSON I/O

Test:

- stable key ordering
- atomic write creates parent directories
- read returns expected dict
- failed write does not leave partial target content

### 5.3 Paths

Test:

- slash normalization
- organism root detection
- task path construction
- path traversal rejection
- output writes remain under `.agentorganism/`

### 5.4 Self-Model

Test:

- self-model includes known roles
- self-model includes known organs
- AgentMitosis availability is recorded
- limitations include clone dependency on AgentMitosis

### 5.5 Roles

Test:

- built-in roles exist
- each role creates a valid capability contract
- unknown role fails cleanly
- role-to-specialization mapping exists for required roles

### 5.6 Registry

Test:

- empty registry creation
- add agent
- duplicate ID rejection
- update health
- query by role
- query by capability
- failed/quarantined/retired agents are excluded from routable queries

### 5.7 Governance

Test:

- stem can differentiate
- non-stem caller cannot differentiate
- dangerous command patterns are denied
- allowed command passes
- registration policy accepts `ready`
- registration policy rejects `failed`

### 5.8 Routing

Test:

- infer documentation capabilities
- infer testing capabilities
- infer security capabilities
- score ready matching agent highest
- reject limitation conflicts
- skip failed agent
- produce missing capability record

### 5.9 Tasks And Assignments

Test:

- task ID generation
- task creation
- plan creation
- assignment creation
- assignment status transitions
- output path construction

### 5.10 Health

Test:

- ready to busy
- busy to ready
- busy to failed
- repeated failure to quarantined
- stale detection

## 6. Integration Tests

### 6.1 CLI Init

Command:

```bash
python -m agentorganism init
```

Assert:

- `.agentorganism/organism.json` exists
- governance exists
- registry exists
- stem self-model exists

### 6.2 CLI Self-Model

Command:

```bash
python -m agentorganism self-model
```

Assert:

- capabilities are written
- limitations are written
- AgentMitosis availability is represented

### 6.3 Differentiation With Fake Adapter

Command:

```bash
python -m agentorganism differentiate --role documentation
```

Assert:

- adapter clone was called
- adapter evaluate was called
- agent registered on ready result
- lineage reference exists

### 6.4 Failed Differentiation

Simulate:

- fake adapter returns `failed`

Assert:

- no ready agent is registered
- failed attempt artifact exists
- CLI exits non-zero

### 6.5 Task Run

Command sequence:

```bash
python -m agentorganism task submit "Run quality review"
python -m agentorganism task run <task-id>
```

Assert:

- task status eventually completed or ready_with_warnings
- routing artifact exists
- assignment artifacts exist
- integration summary exists

### 6.6 Status During Active Work

Simulate:

- long-running assignment executor

Assert:

- status shows agent as busy
- task shows running/evaluating
- JSON reads do not fail
- final state updates cleanly

## 7. Scenario Tests

### 7.1 Repository Quality Review

Fixture:

```text
sample_python_project
```

Expected:

- documentation, testing, and security assignments run
- report includes all three roles
- provenance is present
- readiness is `ready` or `ready_with_warnings`

### 7.2 Test Gap Response

Fixture:

```text
no_tests_project
```

Expected:

- testing assignment reports no tests
- workflow readiness includes warning
- capability/workflow gap memory is updated

### 7.3 Failed Agent Quarantine

Fixture:

```text
broken_project
```

Expected:

- failed testing result updates health
- repeated failure quarantines agent
- router skips quarantined agent

### 7.4 Documentation Differentiation

Setup:

- no documentation agent exists

Expected:

- router detects missing capability
- differentiation creates documentation agent through fake adapter
- task runs after registration

### 7.5 Parallel Visibility

Setup:

- simulated slow executor

Expected:

- registry shows busy/evaluating before work completes
- task status is not stale
- final status is coherent

## 8. Real-World Manual Validation

Run against:

```text
C:\Users\Amitabh\projects\AgentMitosis
C:\Users\Amitabh\projects\AgentMitosis
```

Command sequence:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism differentiate --role security
python -m agentorganism organ run quality-review --workspace .
python -m agentorganism status
```

Acceptance:

- all commands complete or fail with useful artifacts
- no target workspace edits outside `.agentorganism/`
- integrated report includes role provenance
- status is coherent after run

## 9. Regression Tests

Required regression tests:

- registry read during assignment execution shows `busy`
- failed differentiation does not create routable agent
- failed/quarantined agents are skipped
- duplicate agent IDs rejected
- JSON writer never leaves malformed target file
- task output always includes agent provenance

## 10. Verification Commands

Primary:

```bash
python -m pytest
```

Focused:

```bash
python -m pytest tests/test_agentorganism_routing.py
python -m pytest tests/test_agentorganism_workflow.py
python -m pytest tests/test_agentorganism_scenarios.py
```

## 11. MVP Quality Gate

Before calling MVP complete:

- all tests pass
- scenario tests pass
- manual validation has been run on AgentMitosis
- docs match CLI behavior
- artifacts are inspectable by hand
- no required behavior depends on network access
