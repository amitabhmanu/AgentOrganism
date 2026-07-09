# AgentMitosis Business Requirements Document

## 1. Executive Summary

AgentMitosis is a Codex-native agentic harness for inspecting, cloning, specializing, evaluating, and tracking software agents. It provides a practical local harness based on deterministic workspace inspection and reproducible build procedures, while encoding remains a configurable representation layer rather than the core replication mechanism.

The harness will let a Codex-powered agent understand what it is made of, produce a structured clone specification, materialize a child agent workspace, optionally specialize that child for a domain, verify behavior with tests and evals, and record lineage between parent and clone.

## 2. Background

Three existing projects inform the design:

- capability awareness, domain confidence scoring, prerequisite discovery, knowledge gap detection, and tool augmentation;
- source inspection, documentation generation, domain-specific cloning, specialized tools, tool configuration, and configurable encoding;
- a service-oriented clone lifecycle, state snapshots, state hashes, API contracts, validation, monitoring, and governance.

AgentMitosis should combine these into a smaller, local-first Codex harness. It should not begin as a FastAPI/Redis service, and it should not rely on lossy vector or DNA reconstruction to reproduce source code.

## 3. Goals

- Provide a local Codex harness for agent cloning and specialization.
- Generate a deterministic inventory of files, instructions, tools, tests, capabilities, and verification commands.
- Support configurable encoding formats, including a metaphorical DNA codec.
- Create child agent workspaces from explicit clone specifications.
- Track lineage between parent and child agents.
- Assess whether an agent has enough capability for a target domain or should specialize.
- Run verification checks after clone creation and specialization.
- Keep the first implementation lightweight, testable, and CLI-driven.

## 4. Non-Goals

- Do not build a production distributed service in the first version.
- Do not require Redis, FastAPI, JWT, or external infrastructure for the first version.
- Do not use embeddings or DNA strings as the canonical source of truth for source code.
- Do not automatically overwrite or mutate the parent agent.
- Do not claim true biological or autonomous self-replication.
- Do not execute untrusted clone code without explicit verification boundaries.

## 5. Target Users

- Developers building agentic systems with Codex.
- Researchers exploring agent self-modeling and specialization.
- Maintainers who want reproducible agent workspaces and capability manifests.
- Teams that want auditable parent-child lineage for generated agent variants.

## 6. Product Concept

AgentMitosis follows this lifecycle:

```text
inspect -> assess -> encode optionally -> clone -> specialize optionally -> evaluate -> record lineage
```

The central artifact is a structured agent manifest, not a DNA sequence. Encoding is pluggable and exists for portability, visualization, storage, and metaphorical representation.

## 7. Core Use Cases

### 7.1 Inspect Current Agent

As a developer, I want AgentMitosis to inspect a workspace so that I can understand the files, commands, tools, tests, dependencies, and instructions that define the agent.

Expected output:

- `agent_manifest.json`
- optional Markdown summary
- file inventory with hashes
- detected test commands
- detected dependencies
- capability profile

### 7.2 Create Clone Specification

As a developer, I want to create a clone spec so that a child agent can be reproduced from explicit, reviewable instructions.

Expected output:

- included and excluded files
- clone name
- parent metadata
- codec selection
- verification commands
- specialization options

### 7.3 Clone Agent Workspace

As a developer, I want to materialize a child workspace from a clone spec so that I can safely experiment with a variant.

Expected behavior:

- create a clone directory
- copy or generate selected files
- write clone metadata
- preserve lineage information
- run initial verification

### 7.4 Specialize A Clone

As a developer, I want a clone to specialize for a domain so that it can gain targeted instructions, tools, examples, tests, and docs.

Examples:

- browser automation agent
- financial research agent
- Python refactoring agent
- documentation agent
- test-generation agent

### 7.5 Evaluate Clone Readiness

As a developer, I want AgentMitosis to evaluate a clone so that I know whether it behaves well enough to use.

Evaluation should include:

- command-based tests
- static integrity checks
- behavior evals
- capability diff against parent
- specialization-specific checks

### 7.6 Encode Agent Representation

As a developer, I want to encode an agent manifest in different formats so that I can store, compare, transmit, or visualize agent identity.

Required codecs:

- `manifest`: canonical JSON representation
- `markdown`: human-readable summary
- `dna`: metaphorical, reversible representation of selected manifest data

## 8. Functional Requirements

### 8.1 Inspection

- The harness shall scan a target workspace.
- The harness shall exclude common generated and vendor directories by default.
- The harness shall calculate stable file hashes.
- The harness shall identify likely source, config, docs, test, and example files.
- The harness shall detect dependency files such as `requirements.txt`, `pyproject.toml`, `package.json`, and similar.
- The harness shall detect likely verification commands.
- The harness shall produce a structured manifest.

### 8.2 Capability Assessment

- The harness shall maintain a capability profile for the parent and clones.
- The harness shall support domain-level capability assessment.
- The harness shall distinguish base capability from tool-augmented capability.
- The harness shall identify knowledge or tooling gaps for a specialization target.
- The harness shall support non-LLM deterministic assessments where possible.
- LLM-based confidence scoring shall be optional.

### 8.3 Encoding

- The harness shall support configurable encoders.
- The canonical representation shall be structured JSON.
- The DNA codec shall be metaphorical and must not be required for cloning.
- Encoded artifacts shall include codec metadata and source manifest hash.
- Encoders shall be reversible when marked as reversible.

### 8.4 Cloning

- The harness shall create a child workspace from a clone spec.
- The harness shall never overwrite parent files during cloning.
- The harness shall write clone metadata into the child workspace.
- The harness shall preserve parent ID, parent manifest hash, clone timestamp, and clone purpose.
- The harness shall maintain clone lifecycle status.

Lifecycle statuses:

```text
pending
inspecting
preparing
cloning
specializing
evaluating
completed
failed
```

### 8.5 Specialization

- The harness shall apply specialization packs to clones.
- A specialization pack may include instructions, docs, tests, examples, tool configs, and evals.
- The harness shall record specialization changes in lineage metadata.
- The harness shall support custom user-defined specialization packs.

### 8.6 Evaluation

- The harness shall run configured verification commands.
- The harness shall record command results, exit codes, and timestamps.
- The harness shall support behavior eval definitions.
- The harness shall compare parent and clone manifests.
- The harness shall produce a readiness result.

Readiness statuses:

```text
ready
ready_with_warnings
failed
not_evaluated
```

### 8.7 Lineage

- The harness shall record parent-child relationships.
- The harness shall store manifest hashes for parent and child.
- The harness shall record specialization, codec, and evaluation metadata.
- The harness shall provide a lineage summary command.

## 9. Non-Functional Requirements

### 9.1 Reliability

- Clone creation must be deterministic for the same clone spec and source state.
- Manifest hashes must be stable across repeated runs when files do not change.
- Failures must leave enough metadata to diagnose the failed phase.

### 9.2 Safety

- Parent workspaces must be read-only from the harness perspective unless explicitly requested.
- Clone output paths must be validated to avoid writing outside approved directories.
- Destructive operations must require explicit user confirmation.
- Sensitive files such as `.env` must be excluded by default.

### 9.3 Usability

- The first version shall expose a simple CLI.
- Commands shall print concise summaries and write detailed artifacts to disk.
- Generated artifacts shall be human-readable where practical.

### 9.4 Extensibility

- Encoders shall be plugin-like.
- Specialization packs shall be user-extensible.
- Evaluators shall support adding new check types.
- The architecture shall allow a future API or UI without requiring one initially.

### 9.5 Performance

- Inspection should complete quickly for small and medium repositories.
- Large vendor directories and virtual environments must be skipped by default.
- Evaluation time depends on configured commands and shall be reported separately.

## 10. Proposed CLI

```bash
agentmitosis inspect --workspace .
agentmitosis encode --codec manifest
agentmitosis encode --codec dna
agentmitosis clone --name child-agent
agentmitosis specialize --clone agents/child-agent --domain "browser automation"
agentmitosis evaluate --clone agents/child-agent
agentmitosis lineage
```

For local development, the module form may be:

```bash
python -m agentmitosis inspect
python -m agentmitosis clone --name child-agent
```

## 11. Primary Artifacts

```text
.agentmitosis/
  manifests/
    parent.manifest.json
  encodings/
    parent.manifest.md
    parent.dna.txt
  lineage/
    lineage.json
  runs/
    <run_id>.json

agents/
  child-agent/
    .agentmitosis-clone.json
```

## 12. Initial Module Design

```text
agentmitosis/
  __init__.py
  cli.py
  inspector.py
  manifest.py
  encoders/
    __init__.py
    manifest.py
    markdown.py
    dna.py
  cloning.py
  specialization.py
  evaluation.py
  lineage.py
  capability.py
  safety.py
```

## 13. Data Model Sketch

### 13.1 Agent Manifest

```json
{
  "schema_version": "0.1",
  "agent_name": "AgentMitosis",
  "workspace": ".",
  "created_at": "2026-07-07T00:00:00Z",
  "files": [
    {
      "path": "src/core/agent.py",
      "kind": "source",
      "sha256": "..."
    }
  ],
  "dependencies": [],
  "commands": {
    "test": ["python -m pytest"]
  },
  "capabilities": [],
  "tools": [],
  "manifest_hash": "..."
}
```

### 13.2 Clone Metadata

```json
{
  "clone_id": "child-agent",
  "parent_manifest_hash": "...",
  "created_at": "2026-07-07T00:00:00Z",
  "status": "completed",
  "specializations": [],
  "evaluation": {
    "readiness": "ready",
    "commands": []
  }
}
```

## 14. MVP Scope

The MVP shall include:

- workspace inspection
- manifest generation
- manifest hash calculation
- Markdown encoder
- simple DNA encoder for metaphorical representation
- clone spec generation
- local clone materialization
- lineage metadata
- verification command runner
- basic tests for inspection, encoding, cloning, and lineage

The MVP shall not include:

- web UI
- FastAPI service
- Redis/vector database
- JWT authentication
- distributed clone execution
- automatic dependency installation

## 15. Success Metrics

- A user can inspect this repository and generate a manifest.
- A user can create a clone workspace from that manifest.
- A user can run evaluation commands against the clone.
- A user can view lineage between parent and clone.
- Encoding can be switched between at least manifest, Markdown, and DNA codecs.
- Tests cover the core inspect, encode, clone, and evaluate flows.

## 16. Risks And Mitigations

| Risk | Mitigation |
| --- | --- |
| DNA metaphor becomes confused with real cloning | Treat DNA as an optional codec and document it as metaphorical |
| Clone process copies secrets | Exclude sensitive files by default and provide explicit include rules |
| LLM self-assessment is unreliable | Combine confidence scoring with deterministic checks and eval results |
| Harness becomes too infrastructure-heavy | Keep MVP local-first and CLI-driven |
| Clone behavior diverges silently | Use manifest diffs, tests, evals, and lineage metadata |
| Output path mistakes overwrite data | Validate clone paths and never write to parent by default |

## 17. Open Questions

- Should AgentMitosis live inside this repository first, or be created as a new sibling project?
- Should the first clone target be AgentMitosis itself or a minimal demo agent?
- What should count as a Codex-specific capability in the manifest?
- Should specialization packs be plain directories, Python modules, or both?
- How much of Codex thread/tool state can be represented locally in the first version?

## 18. Recommended First Build

Start with a local CLI inside this repository:

```text
agentmitosis inspect
agentmitosis encode --codec markdown
agentmitosis encode --codec dna
agentmitosis clone --name child-agent
agentmitosis evaluate --clone agents/child-agent
```

Once that works, extract AgentMitosis into its own project or package.
