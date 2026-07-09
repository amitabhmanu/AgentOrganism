# AgentOrganism Execution Feedback

## Purpose

AgentOrganism now distinguishes assignment completion from artifact correctness for software-development workflows.

The feedback loop is:

`agent output -> artifact check -> assignment evaluation -> workflow readiness -> memory update -> future routing`

## Software Artifact Checks

When an assignment output includes a generated workspace and the workflow type is `software-development`, the evaluator looks for pytest test files and runs:

`python -m pytest -q`

inside the generated artifact workspace.

The check captures:

- pass/fail status
- pytest exit code
- bounded stdout and stderr evidence
- generated workspace path

## Readiness Impact

- Passing artifact tests keep the assignment `passed`.
- Missing generated tests produce a warning.
- Failing generated tests mark the assignment `failed`.
- Any failed assignment makes the workflow readiness `failed`.

## Memory Impact

Failed assignment evaluations increment the producing agent's `assignments_failed` count in `.agentorganism/memory/performance.json`.

Because routing uses memory score, agents that repeatedly produce broken artifacts become less likely to be chosen when comparable alternatives exist.

## Limits

The MVP evaluator only runs local pytest checks for generated Python artifacts. It does not yet support browser tests, API probes, package builds, mutation tests, or sandboxed execution beyond the local command timeout.
