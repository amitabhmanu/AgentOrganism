# AgentOrganism Schema Specification

## 1. Purpose

This document defines the MVP data artifacts for AgentOrganism. These schemas are intentionally JSON-first, human-readable, and stable enough for tests.

All artifacts use:

- `schema_version`
- UTC ISO-8601 timestamps ending in `Z`
- slash-normalized paths
- stable key ordering when written
- atomic temp-file-then-replace writes

## 2. Artifact Tree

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
          output.json
          output.md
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

## 3. Common Enums

### Agent Health

```text
ready
busy
degraded
stale
failed
quarantined
retired
```

### Task Status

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

### Assignment Status

```text
pending
assigned
running
evaluating
completed
failed
skipped
```

### Readiness

```text
ready
ready_with_warnings
failed
blocked
not_evaluated
```

### Evaluation Status

```text
passed
passed_with_warnings
failed
not_evaluated
```

## 4. `organism.json`

```json
{
  "schema_version": "0.1",
  "organism_id": "agentorganism-local",
  "root": ".",
  "created_at": "2026-07-08T00:00:00Z",
  "updated_at": "2026-07-08T00:00:00Z",
  "stem_agent_id": "stem-agent",
  "agentmitosis_mode": "import",
  "agentmitosis_path": "../AgentMitosis"
}
```

Required fields:

- `schema_version`
- `organism_id`
- `root`
- `created_at`
- `updated_at`
- `stem_agent_id`
- `agentmitosis_mode`

## 5. `stem.self-model.json`

```json
{
  "schema_version": "0.1",
  "stem_agent_id": "stem-agent",
  "created_at": "2026-07-08T00:00:00Z",
  "updated_at": "2026-07-08T00:00:00Z",
  "capabilities": [
    "self_model_generation",
    "agent_registry_management",
    "task_routing",
    "workflow_orchestration"
  ],
  "limitations": [
    "does not perform unrestricted autonomous edits",
    "requires AgentMitosis for clone materialization"
  ],
  "known_roles": ["documentation", "testing", "security"],
  "known_organs": ["quality-review"],
  "authority": ["differentiate_agents", "register_agents", "route_tasks"],
  "agentmitosis_available": true,
  "evidence": ["AgentMitosis import succeeded"]
}
```

## 6. `governance.json`

```json
{
  "schema_version": "0.1",
  "clone_creation": {
    "allowed_callers": ["stem-agent"],
    "max_generation": 2,
    "require_evaluation_before_registration": true,
    "accepted_readiness": ["ready"]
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

## 7. Capability Contract

Capability contracts are embedded in agent records.

```json
{
  "agent_id": "documentation-agent-01",
  "role": "documentation",
  "description": "Produces repository summaries and documentation findings.",
  "capabilities": ["repository_summarization", "document_generation"],
  "limitations": ["cannot prove code correctness"],
  "inputs_supported": ["workspace_path", "task_request"],
  "outputs_produced": ["markdown_report", "findings_json"],
  "tools_required": [],
  "commands_allowed": [],
  "commands_forbidden": ["publish", "delete"],
  "evaluation_commands": [],
  "readiness": "ready",
  "confidence": 0.8,
  "lineage_ref": ".agentmitosis/lineage/lineage.json"
}
```

Validation rules:

- `agent_id` must be non-empty.
- `role` must map to a known role or explicit custom role.
- `confidence` must be between `0.0` and `1.0`.
- `readiness` must be a known readiness value.
- `capabilities` should not be empty for routable agents.

## 8. `registry/agents.json`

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
      "contract": {},
      "health": "ready",
      "load": 0.0,
      "created_at": "2026-07-08T00:00:00Z",
      "updated_at": "2026-07-08T00:00:00Z",
      "last_evaluation": {
        "readiness": "ready",
        "evidence": ["AgentMitosis evaluation passed"],
        "evaluated_at": "2026-07-08T00:00:00Z"
      },
      "lineage": {
        "agentmitosis_clone_id": "documentation-agent-01",
        "parent_agent_id": "stem-agent",
        "generation": 1,
        "lineage_path": ".agentmitosis/lineage/lineage.json"
      }
    }
  ]
}
```

Rules:

- Agent IDs are unique.
- Agents with `failed`, `quarantined`, or `retired` health are not routable.
- `load` is between `0.0` and `1.0`.

## 9. `registry/tissues.json`

```json
{
  "schema_version": "0.1",
  "updated_at": "2026-07-08T00:00:00Z",
  "tissues": [
    {
      "tissue_id": "quality-tissue",
      "name": "Quality Tissue",
      "roles": ["documentation", "testing", "security"],
      "description": "Agents that review repository quality from multiple angles."
    }
  ]
}
```

## 10. `registry/organs.json`

```json
{
  "schema_version": "0.1",
  "updated_at": "2026-07-08T00:00:00Z",
  "organs": [
    {
      "organ_id": "quality-review",
      "name": "Quality Review",
      "required_roles": ["documentation", "testing", "security"],
      "required_capabilities": [
        "repository_summarization",
        "test_discovery",
        "secret_pattern_scanning"
      ],
      "integration_strategy": "role_grouped_report"
    }
  ]
}
```

## 11. `tasks/<task-id>/task.json`

```json
{
  "schema_version": "0.1",
  "task_id": "task-20260708-000001",
  "user_request": "Run a quality review",
  "workspace": ".",
  "status": "submitted",
  "created_at": "2026-07-08T00:00:00Z",
  "updated_at": "2026-07-08T00:00:00Z",
  "required_capabilities": [],
  "risk_level": "medium",
  "plan_path": null,
  "routing_path": null,
  "summary_path": null
}
```

## 12. `tasks/<task-id>/plan.json`

```json
{
  "schema_version": "0.1",
  "task_id": "task-20260708-000001",
  "workflow_type": "quality-review",
  "required_roles": ["documentation", "testing", "security"],
  "required_capabilities": [
    "repository_summarization",
    "test_discovery",
    "secret_pattern_scanning"
  ],
  "steps": [
    {
      "step_id": "documentation-review",
      "role": "documentation",
      "capabilities": ["repository_summarization"]
    }
  ],
  "evaluation_criteria": ["all required roles produced outputs"],
  "integration_strategy": "role_grouped_report"
}
```

## 13. `tasks/<task-id>/routing.json`

```json
{
  "schema_version": "0.1",
  "task_id": "task-20260708-000001",
  "created_at": "2026-07-08T00:00:00Z",
  "selected_agents": ["documentation-agent-01"],
  "missing_capabilities": ["secret_pattern_scanning"],
  "differentiation_requests": [
    {
      "role": "security",
      "reason": "quality-review requires security checks"
    }
  ],
  "rejected_candidates": [
    {
      "agent_id": "testing-agent-01",
      "reason": "role does not match documentation step"
    }
  ],
  "rationale": ["documentation-agent-01 selected because it is ready and matches repository_summarization"]
}
```

## 14. Assignment Record

```json
{
  "schema_version": "0.1",
  "assignment_id": "assignment-documentation-001",
  "task_id": "task-20260708-000001",
  "agent_id": "documentation-agent-01",
  "role": "documentation",
  "status": "assigned",
  "instructions": "Summarize repository structure and documentation gaps.",
  "input_paths": ["."],
  "output_dir": ".agentorganism/tasks/task-20260708-000001/outputs/assignment-documentation-001",
  "created_at": "2026-07-08T00:00:00Z",
  "updated_at": "2026-07-08T00:00:00Z",
  "result_path": null
}
```

## 15. Assignment Output

```json
{
  "schema_version": "0.1",
  "assignment_id": "assignment-documentation-001",
  "agent_id": "documentation-agent-01",
  "role": "documentation",
  "status": "completed",
  "findings": [
    {
      "severity": "info",
      "title": "README present",
      "body": "Repository includes a README.",
      "evidence": ["README.md"]
    }
  ],
  "artifacts": ["output.md"],
  "warnings": [],
  "limitations": ["Static documentation review only"]
}
```

## 16. Evaluation Result

```json
{
  "schema_version": "0.1",
  "subject_id": "assignment-documentation-001",
  "subject_type": "assignment",
  "status": "passed",
  "started_at": "2026-07-08T00:00:00Z",
  "completed_at": "2026-07-08T00:00:01Z",
  "checks": [
    {
      "name": "output_json_exists",
      "status": "passed",
      "details": "output.json exists"
    }
  ],
  "warnings": [],
  "evidence": ["outputs/assignment-documentation-001/output.json"]
}
```

## 17. Memory Files

### `memory/performance.json`

Tracks role and agent outcomes.

```json
{
  "schema_version": "0.1",
  "updated_at": "2026-07-08T00:00:00Z",
  "agents": {
    "documentation-agent-01": {
      "assignments_completed": 1,
      "assignments_failed": 0,
      "warnings_emitted": 0
    }
  }
}
```

### `memory/capability-gaps.json`

Tracks missing capabilities discovered during routing or workflows.

```json
{
  "schema_version": "0.1",
  "updated_at": "2026-07-08T00:00:00Z",
  "gaps": [
    {
      "capability": "browser_ui_validation",
      "count": 1,
      "last_seen_task_id": "task-20260708-000001"
    }
  ]
}
```

## 18. Compatibility Rules

- Schema version `0.1` is MVP-only.
- Readers should ignore unknown fields.
- Writers should preserve only known fields in MVP.
- Future migrations should be explicit and tested.

