# AgentMitosis

AgentMitosis is a local-first Codex harness for inspecting, encoding,
cloning, evaluating, specializing, and tracking agent workspaces.

The MVP is deterministic: cloning copies selected source artifacts from a
manifest. Encoding is optional, and the DNA codec is metaphorical.

## Quick Start

```bash
python -m agentmitosis inspect
python -m agentmitosis encode --codec markdown
python -m agentmitosis encode --codec dna
python -m agentmitosis clone --name child-agent
python -m agentmitosis evaluate --clone agents/child-agent --skip-commands
python -m agentmitosis lineage
```

## Development

```bash
python -m pytest
```
