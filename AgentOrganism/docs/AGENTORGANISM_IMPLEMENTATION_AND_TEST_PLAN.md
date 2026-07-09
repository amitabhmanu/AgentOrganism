# AgentOrganism Implementation And Test Plan

## Summary

Build AgentOrganism at `C:\Users\Amitabh\projects\AgentOrganism`, using its bundled documentation as the source specification.

The MVP will be a local-first Python CLI with no runtime dependencies beyond the standard library. Tests will use `pytest`.

The first release will support:

```text
init -> self-model -> differentiate -> agents -> task submit/plan/run/show -> organ run quality-review -> status
```

AgentMitosis will provide cloning capability through an adapter.

## Key Implementation Changes

- Create new project structure:
  - package: `agentorganism`
  - tests: `tests/test_agentorganism_*.py`
  - docs copied from current repo into `docs/`
  - fixtures under `tests/fixtures/`
- Implement core models:
  - `OrganismConfig`
  - `StemSelfModel`
  - `CapabilityContract`
  - `AgentRecord`
  - `TaskRecord`
  - `TaskPlan`
  - `RoutingDecision`
  - `AssignmentRecord`
  - `AssignmentOutput`
  - `EvaluationResult`
- Implement atomic JSON storage.
- Implement CLI with `argparse`.
- Implement initialization and self-model generation.
- Implement role templates and capability contracts.
- Implement registry and health transitions.
- Implement governance checks.
- Implement fake and real AgentMitosis adapters.
- Implement differentiation and registration policy.
- Implement deterministic task routing.
- Implement assignments and report-only executors.
- Implement quality-review organ.
- Implement integrated report generation.
- Implement memory updates for performance and capability gaps.

## Implementation Order

1. Create sibling project skeleton and copy AgentOrganism docs.
2. Implement JSON I/O, path helpers, models, and serialization tests.
3. Implement `init` and default artifact tree.
4. Implement self-model generation.
5. Implement roles and capability contracts.
6. Implement registry and health state transitions.
7. Implement `agents` and `status`.
8. Implement fake AgentMitosis adapter.
9. Implement real AgentMitosis adapter.
10. Implement `differentiate`.
11. Implement task creation and planning.
12. Implement routing.
13. Implement assignments and deterministic executors.
14. Implement quality-review organ.
15. Implement evaluation and integration summary.
16. Implement memory updates.
17. Run full automated tests.
18. Run realistic validation against AgentMitosis.
19. Update docs to match actual behavior.

## Test Plan

### Unit Tests

- model serialization round trips
- enum validation
- atomic JSON writes
- path normalization
- self-model generation
- role template validation
- capability contract validation
- registry add/update/query
- duplicate agent rejection
- health transitions
- governance allow/deny
- routing inference
- routing scoring
- limitation conflict rejection
- task and assignment creation
- fake adapter behavior
- integration summary generation
- memory updates

### Integration Tests

- CLI help
- `init` writes expected tree
- `self-model` writes capabilities and limitations
- `differentiate --role documentation` registers agent through fake adapter
- failed differentiation does not register ready agent
- `agents` lists registry
- `status` handles empty and populated state
- `task submit` writes task
- `task plan` writes plan
- `task run` writes routing, assignments, outputs, evaluations, and integration summary
- `organ run quality-review` completes on fixture

### Scenario Tests

- quality review on sample Python project
- no-tests project produces warning and memory gap
- failed testing assignment changes health
- quarantined agent is not routed
- router differentiates missing documentation agent when allowed
- status reads transitional busy state during slow executor

### Manual Real-World Tests

Run against:

```text
C:\Users\Amitabh\projects\AgentMitosis
C:\Users\Amitabh\projects\AgentMitosis
```

Commands:

```bash
python -m agentorganism init
python -m agentorganism self-model
python -m agentorganism differentiate --role documentation
python -m agentorganism differentiate --role testing
python -m agentorganism differentiate --role security
python -m agentorganism organ run quality-review --workspace .
python -m agentorganism status
```

## Verification Commands

Primary:

```bash
python -m pytest
```

Focused:

```bash
python -m pytest tests/test_agentorganism_models.py
python -m pytest tests/test_agentorganism_registry.py
python -m pytest tests/test_agentorganism_workflow.py
python -m pytest tests/test_agentorganism_scenarios.py
```

Manual CLI smoke:

```bash
python -m agentorganism --help
python -m agentorganism init
python -m agentorganism status
```

## Assumptions And Defaults

- First implementation lives in `C:\Users\Amitabh\projects\AgentOrganism`.
- Python package name is `agentorganism`.
- Artifact directory is `.agentorganism`.
- AgentMitosis sibling path is `C:\Users\Amitabh\projects\AgentMitosis`.
- CLI uses `argparse`.
- Data models use dataclasses.
- Runtime uses standard library only.
- Tests use `pytest`.
- Assignment execution is report-only for MVP.
- Quality-review is the first workflow organ.
- Initial roles are documentation, testing, and security.

## MVP Done Criteria

- `python -m pytest` passes.
- CLI commands work in a fresh workspace.
- Fake adapter tests cover success and failure paths.
- Real adapter can differentiate at least one AgentMitosis-backed clone.
- Quality-review organ runs on a realistic local repository.
- Integrated report includes agent provenance.
- Status remains accurate during active workflow execution.
- Docs are updated to match actual implementation.
