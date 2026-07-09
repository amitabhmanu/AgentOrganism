# AgentOrganism Execution Policy

## Purpose

AgentOrganism routes all local validation commands through one governed execution boundary.

The boundary validates:

- command allowlist membership
- forbidden command patterns
- working-directory containment
- shell prohibition
- execution timeout
- bounded stdout and stderr capture

## Default Policy

The default governance configuration allows:

- `python -m pytest`
- `python -m compileall`

Shell execution is disabled. Commands may run only inside the organism workspace, including generated task artifacts under `.agentorganism/tasks`.

Python bytecode generation is disabled for governed commands to reduce writes into reviewed workspaces. Pytest cache paths are directed into task output artifacts when the testing work loop reviews an external target.

## Execution Record

Each governed command produces a structured record containing:

- normalized command key and argument list
- working directory
- status and exit code
- duration
- bounded stdout and stderr
- timeout error when applicable

## Current Isolation Level

This is an application-level policy boundary, not an operating-system sandbox.

It prevents unapproved commands, shell expansion, cwd escapes, and unbounded execution through AgentOrganism's command runner. It does not yet provide process-level network isolation, CPU or memory quotas, filesystem virtualization, or container isolation.
