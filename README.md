# AgentOrganism

AgentOrganism is a local-first orchestration runtime for building and operating
networks of differentiated software agents. It models an agent network as an
organism: agents specialize into roles, collaborate through tissues and organs,
execute governed workflows, learn from outcomes, and recover from failure.

The repository also includes AgentMitosis, the companion toolkit used to
inspect, replicate, specialize, evaluate, and track agent lineage.

## What it does

- Maintains a self-model of available capabilities and capability gaps.
- Registers agents, roles, tissues, organs, and specialization contracts.
- Routes tasks by capability, readiness, health, risk, and governance policy.
- Runs multi-agent workflows with assignments, evaluations, and integrated
  outputs.
- Supports Codex, deterministic, and automatic runtime selection.
- Records routing history and performance feedback for adaptive decisions.
- Detects failed or stale work and provides recovery and quarantine paths.
- Uses AgentMitosis to create and evaluate differentiated agents when a
  required capability is missing.

AgentOrganism is framework-independent and has no runtime dependencies outside
the Python standard library.

## Repository layout

```text
.
├── AgentOrganism/
│   ├── agentorganism/     # orchestration runtime and CLI
│   ├── docs/              # design, schemas, policies, and plans
│   ├── tests/             # unit, scenario, and workflow tests
│   └── .agentorganism/    # example organism state and experiment records
└── AgentMitosis/
    ├── agentmitosis/      # inspection, replication, and evaluation toolkit
    ├── docs/              # product and technical specifications
    └── tests/             # unit and integration tests
```

## Requirements

- Python 3.11 or newer
- `pytest` for running the test suites
- Codex CLI only when using the `codex` runtime backend

## Quick start

Run commands from the `AgentOrganism` directory:

```powershell
cd AgentOrganism
python -m agentorganism --workspace . init --agentmitosis-path ..\AgentMitosis
python -m agentorganism --workspace . self-model
python -m agentorganism --workspace . status
```

Submit, plan, and run a task:

```powershell
python -m agentorganism --workspace . task submit "Review this project and improve its test coverage"
python -m agentorganism --workspace . task plan <task-id>
python -m agentorganism --workspace . task run <task-id>
python -m agentorganism --workspace . task show <task-id>
```

The task commands persist plans, assignments, outputs, evaluations, and the
integration summary under `.agentorganism/tasks/<task-id>/`.

## Runtime configuration

Inspect the active runtime:

```powershell
python -m agentorganism --workspace . runtime status
python -m agentorganism --workspace . runtime smoke-test
```

Choose a backend:

```powershell
python -m agentorganism --workspace . runtime set codex
python -m agentorganism --workspace . runtime set deterministic
python -m agentorganism --workspace . runtime set auto --allow-fallback
```

- `codex` executes assignments through the configured Codex CLI.
- `deterministic` uses the built-in local executor.
- `auto` selects an available runtime and can optionally fall back to the
  deterministic executor.

Runtime and governance settings are stored in
`.agentorganism/governance.json`.

## Agents and specialization

List registered agents:

```powershell
python -m agentorganism --workspace . agents
python -m agentorganism --workspace . agents --role testing --health ready
```

Create a differentiated agent through AgentMitosis:

```powershell
python -m agentorganism --workspace . differentiate --role security --name security-agent
```

Use `--source <path>` to select a source workspace and `--accept-warnings` when
an evaluation is usable but not completely clean.

## Organs and workflows

List available organs:

```powershell
python -m agentorganism --workspace . organ list
python -m agentorganism --workspace . tissue list
```

Run an organ against a workspace:

```powershell
python -m agentorganism --workspace . organ run software-development `
  --workspace C:\path\to\project `
  --use-case "Implement and validate the requested feature"
```

## Tests

The projects have independent test suites:

```powershell
cd AgentOrganism
python -m pytest

cd ..\AgentMitosis
python -m pytest
```

AgentOrganism includes unit tests, end-to-end scenarios, specialization tests,
software-development workflow tests, and fixtures for success and failure
paths. AgentMitosis tests cover its CLI, encoders, cloning, inspection,
evaluation, hashing, safety, lineage, and models.

## Documentation

Detailed design and operational material lives in:

- [`AgentOrganism/docs`](AgentOrganism/docs)
- [`AgentMitosis/docs`](AgentMitosis/docs)

Start with the AgentOrganism solution design, CLI specification, execution
policy, implementation and test plan, and recovery documentation.
