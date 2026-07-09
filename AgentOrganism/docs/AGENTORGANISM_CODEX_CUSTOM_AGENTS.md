# AgentOrganism Codex Custom Agents

## Architecture

AgentOrganism remains framework-independent. The organism
invokes the local Codex CLI through a standard-library subprocess adapter.

```text
capability contract
  -> persisted role profile
  -> assignment context and bounded file inventory
  -> Codex sandbox
  -> JSON-schema result
  -> validation
  -> evaluation, memory, recovery, and integration
```

## Safety

- No shell invocation is used.
- Review roles run read-only.
- Producer roles run from the task directory.
- Generated workspaces must resolve beneath the assignment output directory.
- Invalid or incomplete structured results fail the assignment.
- Codex failures do not silently use deterministic behavior.

## Configuration

Set `.agentorganism/governance.json`:

```json
{
  "agent_runtime": {
    "backend": "codex",
    "timeout_seconds": 180,
    "allow_deterministic_fallback": false
  }
}
```

Use `deterministic` for offline repeatable tests. `auto` is available only for
deployments that deliberately accept an explicitly configured fallback.

The CLI exposes runtime configuration and diagnostics:

```text
python -m agentorganism runtime status
python -m agentorganism runtime set codex --executable C:\tools\codex.exe
python -m agentorganism runtime smoke-test
python -m agentorganism runtime set auto --allow-fallback
```

`agent_runtime.executable` may be a command on `PATH` or an absolute path. This
is useful on Windows when the desktop app's binary lives under the protected
`WindowsApps` package directory; a separately installed CLI or an executable
copy outside that directory can be selected explicitly.

## Current Environment Note

The integration is covered with a fake Codex runtime and end-to-end organism
tests. A live acceptance run additionally requires an installed, authenticated,
and executable Codex CLI.
