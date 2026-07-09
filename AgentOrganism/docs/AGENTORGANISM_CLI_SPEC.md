# AgentOrganism CLI Specification

## 1. Purpose

This document defines the MVP command-line interface for AgentOrganism.

The CLI is local-first and uses:

```bash
python -m agentorganism
```

An installed console script named `agentorganism` may be added later.

## 2. Global Behavior

Global options:

```bash
python -m agentorganism --help
python -m agentorganism --workspace PATH <command>
python -m agentorganism --json <command>
```

Rules:

- Default workspace is the current directory.
- Commands write detailed artifacts to `.agentorganism/`.
- Commands print concise summaries.
- `--json` prints machine-readable command output where practical.

Exit codes:

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Validation or runtime failure |
| 2 | CLI usage error |
| 3 | Governance denial |
| 4 | Required capability unavailable |

## 3. `init`

Command:

```bash
python -m agentorganism init
```

Options:

```text
--workspace PATH
--agentmitosis-path PATH
--force
```

Behavior:

- creates `.agentorganism/`
- writes `organism.json`
- writes default `governance.json`
- writes empty registry files
- writes default tissues and organs
- writes initial stem self-model

Default behavior fails if `.agentorganism/organism.json` already exists. `--force` may refresh defaults without deleting tasks or registry records.

Example output:

```text
Initialized AgentOrganism at .agentorganism
Stem agent: stem-agent
Known roles: documentation, testing, security
```

## 4. `self-model`

Command:

```bash
python -m agentorganism self-model
```

Options:

```text
--workspace PATH
--refresh
```

Behavior:

- detects AgentMitosis availability
- lists known roles and organs
- records stem capabilities and limitations
- writes `stem.self-model.json`

Example output:

```text
Stem self-model written: .agentorganism/stem.self-model.json
AgentMitosis: available
Capabilities: 4
Limitations: 2
```

## 5. `status`

Command:

```bash
python -m agentorganism status
```

Options:

```text
--workspace PATH
--json
```

Behavior:

- summarizes organism config
- counts agents by health
- lists active tasks
- reports capability gaps

Example output:

```text
Organism: agentorganism-local
Agents: 3 ready, 0 busy, 0 failed, 0 quarantined
Active tasks: 0
Capability gaps: 0
```

## 6. `agents`

Command:

```bash
python -m agentorganism agents
```

Options:

```text
--role ROLE
--health HEALTH
--json
```

Behavior:

- lists registered agents
- shows role, health, readiness, load, and workspace

Example:

```bash
python -m agentorganism agents --role testing
```

## 7. `differentiate`

Command:

```bash
python -m agentorganism differentiate --role documentation
```

Options:

```text
--role ROLE
--name NAME
--source PATH
--accept-warnings
--json
```

Behavior:

- validates role
- validates governance
- requests clone through AgentMitosis
- evaluates clone through AgentMitosis
- registers clone if readiness policy passes
- records failed attempts if not

Default source is the active workspace.

Example output:

```text
Differentiated documentation-agent-01
Health: ready
Readiness: ready
Lineage: .agentmitosis/lineage/lineage.json
```

Failures:

- unknown role: exit `1`
- AgentMitosis unavailable: exit `1`
- governance denial: exit `3`
- clone readiness failed: exit `1`

## 8. `task submit`

Command:

```bash
python -m agentorganism task submit "Add regression tests for the parser"
```

Options:

```text
--workspace PATH
--risk low|medium|high
--json
```

Behavior:

- creates task directory
- writes `task.json`
- infers preliminary capabilities
- prints task ID

Example output:

```text
Submitted task-20260708-000001
Required capabilities: test_discovery, test_execution
```

## 9. `task plan`

Command:

```bash
python -m agentorganism task plan <task-id>
```

Options:

```text
--workflow TYPE
--json
```

Behavior:

- loads task
- infers or applies workflow type
- writes `plan.json`
- updates task status to `planned`

Example:

```bash
python -m agentorganism task plan task-20260708-000001 --workflow quality-review
```

## 10. `task run`

Command:

```bash
python -m agentorganism task run <task-id>
```

Options:

```text
--allow-differentiate
--no-differentiate
--json
```

Behavior:

- creates plan if missing
- routes task
- optionally differentiates missing roles
- creates assignments
- marks agents busy
- runs deterministic assignment executors
- evaluates outputs
- integrates report
- updates memory and health

Default differentiation behavior should follow governance policy.

Example output:

```text
Completed task-20260708-000001
Readiness: ready_with_warnings
Summary: .agentorganism/tasks/task-20260708-000001/integration-summary.md
```

## 11. `task show`

Command:

```bash
python -m agentorganism task show <task-id>
```

Options:

```text
--json
```

Behavior:

- prints task status
- prints selected agents
- prints assignment statuses
- prints summary path
- prints warnings and limitations

## 12. `tissue list`

Command:

```bash
python -m agentorganism tissue list
```

Behavior:

- lists known tissues and roles

## 13. `organ list`

Command:

```bash
python -m agentorganism organ list
```

Behavior:

- lists known workflow organs

## 14. `organ run`

Command:

```bash
python -m agentorganism organ run quality-review --workspace .
```

Options:

```text
--workspace PATH
--allow-differentiate
--no-differentiate
--json
```

Behavior:

- creates a task for the organ
- creates plan from organ definition
- routes and runs workflow
- writes integration summary

Required MVP organ:

```text
quality-review
```

## 15. CLI Help Requirements

Every command must provide useful `--help` output.

Required tests:

```bash
python -m agentorganism --help
python -m agentorganism init --help
python -m agentorganism differentiate --help
python -m agentorganism task --help
python -m agentorganism organ --help
```

## 16. Output Policy

Human output should be concise and include:

- action result
- status or readiness
- artifact paths
- next useful command when deterministic

Detailed data belongs in artifacts, not noisy terminal output.

