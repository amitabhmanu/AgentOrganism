# AgentOrganism Agent Work Loops

## Purpose

Agent work loops replace role-specific executor branches with a bounded agent runtime contract.

AgentOrganism supports real Codex custom-agent execution behind the work-loop contract:

```text
assignment envelope
  -> role capability contract
  -> bounded output workspace
  -> work-loop execution
  -> findings, files, warnings, limitations, specialization requests
```

## Rules

- Work loops may write only inside the assignment output directory.
- Work loops receive task instructions, target workspace, input file inventory, role, and agent ID.
- Work loops return structured results, not terminal-only output.
- Generated source and tests must be referenced as evidence.
- Specialization requests are emitted as structured data and fulfilled by the stem/governance path.

## Runtime Backends

- `codex`: invokes `codex exec` with a role profile, explicit sandbox, structured output schema, timeout, and assignment context.
- `deterministic`: offline implementation used by repeatable automated tests and supported template workflows.
- `auto`: may fall back only when `allow_deterministic_fallback` is explicitly enabled.

The default remains `deterministic` so initialization never creates an implicit
external model dependency. Set `agent_runtime.backend` to `codex` in
`.agentorganism/governance.json` to require genuine Codex execution.

## Custom Agent Profiles

Profiles are persisted under `.agentorganism/agents/profiles/`. Each profile
defines role instructions, capabilities, limitations, available tools, context
policy, sandbox mode, specialization authority, and the structured output
contract. Review agents are read-only. Producer agents may write only within
their assignment artifact workspace.

## Offline Work Loops

- `product`: frames use case and acceptance criteria.
- `developer`: handles generic small implementations or requests a super-specialist.
- `math-developer`: implements deterministic arithmetic Python use cases.
- `testing`: discovers tests and runs allowed pytest command.
- `security`: performs static pattern checks.
- `documentation`: scans documentation coverage.

## Output Contract

Assignment output includes:

```json
{
  "work_loop": "bounded_artifact_work_loop",
  "generated_workspace": "...",
  "findings": [],
  "warnings": [],
  "limitations": [],
  "specialization_requests": []
}
```

Codex events, the structured final result, runtime identity, findings, evidence,
limitations, and specialization requests are retained with assignment artifacts.
