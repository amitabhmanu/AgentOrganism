# AgentMitosis Solution Design

## 1. Purpose

This document describes the technical design for AgentMitosis, a Codex-native harness for inspecting, cloning, specializing, evaluating, encoding, and tracking software agents.

The design follows the BRD in `docs/AGENTMITOSIS_BRD.md` and combines the strongest ideas from the existing related projects:

- capability awareness and tool-augmented confidence;
- cloning workflows, specialization, tools, and configurable encoding;
- orchestration lifecycle, state snapshots, lineage, validation, and governance.

AgentMitosis is intentionally local-first for the MVP. It should run as a CLI and write artifacts to disk. A service/API layer can be added later.

## 2. Design Principles

- Deterministic cloning beats lossy reconstruction.
- Encoding is optional and configurable.
- The canonical source of truth is a structured manifest.
- DNA is a metaphorical codec, not the replication mechanism.
- Clones must be auditable through lineage metadata.
- Parent workspaces are read-only by default.
- Safety and verification are part of cloning, not afterthoughts.
- The system should be useful without network access or external services.

## 3. System Overview

AgentMitosis is organized around a lifecycle:

```text
inspect -> assess -> encode -> clone -> specialize -> evaluate -> record lineage
```

Not every lifecycle phase is required for every run. For example, a user can inspect only, encode only, or clone without specialization.

```mermaid
flowchart LR
    A["Workspace"] --> B["Inspector"]
    B --> C["Agent Manifest"]
    C --> D["Capability Assessor"]
    C --> E["Encoder Registry"]
    C --> F["Clone Orchestrator"]
    E --> G["Encoded Artifacts"]
    F --> H["Clone Workspace"]
    H --> I["Specializer"]
    I --> J["Evaluator"]
    J --> K["Lineage Store"]
    F --> K
    C --> K
```

## 4. Runtime Shape

The MVP runs locally:

```text
User -> CLI -> AgentMitosis modules -> filesystem artifacts
```

No FastAPI, Redis, database, JWT, Prometheus, or background worker is required for MVP.

Future versions may add:

- REST API
- Streamlit or web UI
- remote clone execution
- vector-backed knowledge search
- Codex thread orchestration
- packaged plugins or skills

## 5. Proposed Package Structure

```text
agentmitosis/
  __init__.py
  __main__.py
  cli.py
  config.py
  models.py
  inspector.py
  classifier.py
  capability.py
  cloning.py
  specialization.py
  evaluation.py
  lineage.py
  safety.py
  hashing.py
  workspace.py
  encoders/
    __init__.py
    base.py
    registry.py
    manifest.py
    markdown.py
    dna.py
  packs/
    README.md
tests/
  test_inspector.py
  test_encoders.py
  test_cloning.py
  test_evaluation.py
  test_lineage.py
```

For the current repository, this package can initially live beside `src/` without disrupting existing code.

## 6. Core Components

### 6.1 CLI

File: `agentmitosis/cli.py`

Responsibilities:

- Parse commands and options.
- Load configuration.
- Create run context.
- Call lifecycle services.
- Print concise summaries.
- Return appropriate exit codes.

Initial commands:

```bash
python -m agentmitosis inspect --workspace .
python -m agentmitosis encode --codec markdown
python -m agentmitosis encode --codec dna
python -m agentmitosis clone --name child-agent
python -m agentmitosis specialize --clone agents/child-agent --domain "browser automation"
python -m agentmitosis evaluate --clone agents/child-agent
python -m agentmitosis lineage
```

### 6.2 Inspector

File: `agentmitosis/inspector.py`

Responsibilities:

- Walk the workspace.
- Apply default and user-provided exclude rules.
- Identify file kinds.
- Calculate file hashes.
- Detect dependencies.
- Detect likely verification commands.
- Produce an `AgentManifest`.

Default excluded paths:

```text
.git/
.venv/
venv/
env/
__pycache__/
.pytest_cache/
node_modules/
dist/
build/
htmlcov/
.coverage
.env
*.pyc
*.pyo
*.pyd
```

File kind classification:

| Kind | Examples |
| --- | --- |
| source | `.py`, `.ts`, `.js`, `.go`, `.rs` |
| test | `tests/**`, `test_*.py`, `*.test.ts` |
| docs | `.md`, `docs/**`, `README*` |
| config | `.toml`, `.yaml`, `.json`, `.ini`, `.cfg` |
| script | `.ps1`, `.sh`, `.bat`, `run_*.py` |
| example | `examples/**` |
| generated | coverage, cache, compiled artifacts |
| unknown | included text files that do not match another category |

### 6.3 Capability Assessor

File: `agentmitosis/capability.py`

Responsibilities:

- Build a capability profile from detected files, dependencies, docs, tests, tools, and optional user input.
- Support domain-level assessment.
- Track base capability and tool-augmented capability separately.
- Identify missing capabilities for a specialization target.

MVP capability assessment should be deterministic. Example heuristics:

- If Playwright dependency exists, mark `browser_automation`.
- If Streamlit exists, mark `ui_demo`.
- If pytest exists, mark `test_execution`.
- If docs contain MCP config, mark `mcp_tooling`.
- If OpenAI dependencies exist, mark `llm_integration`.

Optional future LLM-assisted assessment:

- domain confidence scoring
- prerequisite discovery
- gap explanation
- specialization recommendation

### 6.4 Encoder Registry

Files:

- `agentmitosis/encoders/base.py`
- `agentmitosis/encoders/registry.py`
- `agentmitosis/encoders/manifest.py`
- `agentmitosis/encoders/markdown.py`
- `agentmitosis/encoders/dna.py`

Responsibilities:

- Provide a standard encoder interface.
- Register encoders by name.
- Encode a manifest into an artifact.
- Optionally decode reversible encodings.
- Attach codec metadata to artifacts.

Interface:

```python
class Encoder:
    name: str
    reversible: bool

    def encode(self, manifest: AgentManifest) -> EncodedArtifact:
        ...

    def decode(self, artifact: EncodedArtifact) -> AgentManifest:
        ...
```

Required MVP codecs:

| Codec | Purpose | Reversible |
| --- | --- | --- |
| manifest | canonical JSON | yes |
| markdown | human-readable report | no |
| dna | metaphorical representation of selected manifest data | yes for encoded payload |

DNA codec design:

- Serialize selected manifest fields as canonical JSON.
- Compress or base64-encode if needed.
- Convert bytes to base pairs using a deterministic mapping.
- Include header metadata with codec version and source manifest hash.
- Decode back to the selected payload, not necessarily the full workspace.

Example byte mapping:

```text
00 -> A
01 -> C
10 -> G
11 -> T
```

### 6.5 Clone Orchestrator

File: `agentmitosis/cloning.py`

Responsibilities:

- Manage clone lifecycle.
- Validate clone request.
- Create clone plan.
- Materialize clone workspace.
- Write clone metadata.
- Update lineage.
- Trigger evaluation when requested.

Lifecycle states:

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

MVP clone strategy:

- Copy selected files from parent to child.
- Preserve relative paths.
- Exclude sensitive/generated paths.
- Write `.agentmitosis-clone.json` in clone root.
- Do not install dependencies automatically.
- Do not run clone code unless evaluation is requested.

Clone request inputs:

- clone name
- source workspace
- output base directory
- include/exclude rules
- specialization target
- evaluation flag
- codec selection

### 6.6 Specializer

File: `agentmitosis/specialization.py`

Responsibilities:

- Apply specialization packs.
- Add clone-specific docs, instructions, evals, examples, and optional config.
- Record applied specializations.
- Avoid overwriting existing clone files unless explicitly allowed.

Specialization pack structure:

```text
specializations/
  browser_automation/
    pack.json
    instructions.md
    evals.json
    examples/
    files/
```

`pack.json` fields:

```json
{
  "name": "browser_automation",
  "description": "Adds browser automation guidance and evals",
  "capabilities": ["browser_automation"],
  "files": [],
  "evals": [],
  "instructions": "instructions.md"
}
```

MVP may support simple built-in packs as static directories.

### 6.7 Evaluator

File: `agentmitosis/evaluation.py`

Responsibilities:

- Run verification commands.
- Run deterministic checks.
- Run behavior evals where possible.
- Record outputs, durations, and exit codes.
- Produce readiness status.

Evaluation types:

| Type | Description | MVP |
| --- | --- | --- |
| command | run shell command in clone workspace | yes |
| file_exists | assert required files exist | yes |
| manifest_diff | compare parent and clone manifests | yes |
| behavior | task-style eval | later |
| lint/typecheck | configured static checks | optional |

Readiness statuses:

```text
ready
ready_with_warnings
failed
not_evaluated
```

Command execution policy:

- Commands must run inside the clone workspace.
- Results are recorded even on failure.
- Timeouts should be configurable.
- Evaluation should not mutate parent workspace.

### 6.8 Lineage Store

File: `agentmitosis/lineage.py`

Responsibilities:

- Record parent-child relationships.
- Store run metadata.
- Store manifest hashes.
- Store specialization and evaluation outcomes.
- Provide lineage summaries.

Storage:

```text
.agentmitosis/lineage/lineage.json
.agentmitosis/runs/<run_id>.json
```

Lineage entry:

```json
{
  "clone_id": "child-agent",
  "parent_workspace": ".",
  "clone_workspace": "agents/child-agent",
  "parent_manifest_hash": "...",
  "clone_manifest_hash": "...",
  "created_at": "2026-07-07T00:00:00Z",
  "status": "completed",
  "specializations": [],
  "evaluation_readiness": "ready"
}
```

### 6.9 Safety Layer

File: `agentmitosis/safety.py`

Responsibilities:

- Validate paths.
- Prevent writes outside allowed output roots.
- Exclude secrets by default.
- Require explicit flags for risky operations.
- Detect parent/clone path overlap.

Safety checks:

- output path must not equal source workspace
- output path must not be inside `.git`
- output path must resolve under configured output root
- clone name must be sanitized
- `.env`, secret files, and key files excluded by default

### 6.10 Hashing And Canonicalization

File: `agentmitosis/hashing.py`

Responsibilities:

- Calculate SHA-256 hashes for files.
- Create canonical JSON strings.
- Calculate manifest hash.
- Support stable ordering.

Rules:

- Sort dictionary keys.
- Sort file entries by path.
- Normalize paths to POSIX-style separators in artifacts.
- Store timestamps separately from hash inputs where deterministic hashes are required.

## 7. Data Models

MVP can use dataclasses plus explicit JSON serialization. Pydantic can be added later if stronger validation is useful.

### 7.1 AgentManifest

```python
@dataclass
class AgentManifest:
    schema_version: str
    agent_name: str
    workspace: str
    created_at: str
    files: list[FileEntry]
    dependencies: list[DependencyEntry]
    commands: dict[str, list[str]]
    capabilities: list[CapabilityEntry]
    tools: list[ToolEntry]
    manifest_hash: str
```

### 7.2 FileEntry

```python
@dataclass
class FileEntry:
    path: str
    kind: str
    size_bytes: int
    sha256: str
    included: bool
    reason: str
```

### 7.3 CloneSpec

```python
@dataclass
class CloneSpec:
    clone_name: str
    source_workspace: str
    output_workspace: str
    parent_manifest_hash: str
    include: list[str]
    exclude: list[str]
    codec: str | None
    specialization: str | None
    evaluate: bool
```

### 7.4 CloneMetadata

```python
@dataclass
class CloneMetadata:
    clone_id: str
    parent_manifest_hash: str
    clone_manifest_hash: str | None
    created_at: str
    status: str
    specializations: list[str]
    evaluation: EvaluationSummary
```

### 7.5 EvaluationResult

```python
@dataclass
class EvaluationResult:
    readiness: str
    started_at: str
    completed_at: str
    command_results: list[CommandResult]
    checks: list[CheckResult]
    warnings: list[str]
```

## 8. Artifact Layout

Inside the parent workspace:

```text
.agentmitosis/
  config.json
  manifests/
    parent.manifest.json
  encodings/
    parent.manifest.md
    parent.dna.txt
  lineage/
    lineage.json
  runs/
    20260707T120000-inspect.json
    20260707T120100-clone-child-agent.json
```

Inside the clone workspace:

```text
agents/
  child-agent/
    .agentmitosis-clone.json
    <copied project files>
```

## 9. Command Designs

### 9.1 `inspect`

Command:

```bash
python -m agentmitosis inspect --workspace . --output .agentmitosis/manifests/parent.manifest.json
```

Flow:

1. Resolve workspace.
2. Load ignore rules.
3. Scan files.
4. Classify files.
5. Detect dependencies and commands.
6. Build capability profile.
7. Compute manifest hash.
8. Write manifest.
9. Record run.

Exit codes:

- `0`: success
- `1`: validation or runtime failure

### 9.2 `encode`

Command:

```bash
python -m agentmitosis encode --codec dna --manifest .agentmitosis/manifests/parent.manifest.json
```

Flow:

1. Load manifest.
2. Resolve codec.
3. Encode manifest or selected payload.
4. Write encoded artifact.
5. Record run.

### 9.3 `clone`

Command:

```bash
python -m agentmitosis clone --name child-agent --workspace . --output agents
```

Flow:

1. Validate source workspace.
2. Inspect source if manifest not supplied.
3. Build clone spec.
4. Validate output path.
5. Create output directory.
6. Copy included files.
7. Write clone metadata.
8. Inspect clone and compute clone manifest hash.
9. Update lineage.
10. Optionally evaluate.

### 9.4 `specialize`

Command:

```bash
python -m agentmitosis specialize --clone agents/child-agent --domain "browser automation"
```

Flow:

1. Load clone metadata.
2. Resolve specialization pack.
3. Apply instructions/docs/evals/files.
4. Update clone metadata.
5. Update lineage.

### 9.5 `evaluate`

Command:

```bash
python -m agentmitosis evaluate --clone agents/child-agent
```

Flow:

1. Load clone metadata.
2. Load or infer verification commands.
3. Run checks.
4. Run commands.
5. Compute readiness.
6. Write evaluation result.
7. Update clone metadata and lineage.

### 9.6 `lineage`

Command:

```bash
python -m agentmitosis lineage
```

Flow:

1. Load lineage store.
2. Print parent-child relationships.
3. Include status, readiness, manifest hashes, and specializations.

## 10. Clone Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> inspecting
    inspecting --> preparing
    preparing --> cloning
    cloning --> specializing
    cloning --> evaluating
    specializing --> evaluating
    evaluating --> completed
    cloning --> completed
    inspecting --> failed
    preparing --> failed
    cloning --> failed
    specializing --> failed
    evaluating --> failed
    completed --> [*]
    failed --> [*]
```

## 11. Security And Safety Design

### 11.1 Secret Handling

Default exclusions:

```text
.env
.env.*
*.pem
*.key
*secret*
*secrets*
```

The user may explicitly include sensitive files only with an override flag, but the MVP should avoid implementing that unless needed.

### 11.2 Path Safety

All target paths must be resolved and checked.

Invalid clone targets:

- the source workspace itself
- a parent of the source workspace
- `.git`
- virtual environment directories
- paths outside the allowed workspace root unless explicitly configured

### 11.3 Destructive Operations

MVP behavior:

- fail if clone output already exists
- no automatic overwrite
- no deletion
- no dependency installation

Future behavior may add `--force`, but it should be explicit and guarded.

## 12. Configuration

Configuration file:

```text
.agentmitosis/config.json
```

Example:

```json
{
  "schema_version": "0.1",
  "default_output_dir": "agents",
  "default_manifest_path": ".agentmitosis/manifests/parent.manifest.json",
  "exclude": [
    ".git/**",
    ".venv/**",
    "__pycache__/**",
    ".env"
  ],
  "verification_commands": [
    "python -m pytest"
  ],
  "default_codec": "manifest"
}
```

Config precedence:

1. CLI flags
2. `.agentmitosis/config.json`
3. built-in defaults

## 13. Testing Strategy

### 13.1 Unit Tests

- file classification
- exclusion logic
- path safety
- manifest hashing
- JSON encoder
- Markdown encoder
- DNA encoder round-trip
- clone spec validation
- lineage entry creation

### 13.2 Integration Tests

- inspect a fixture workspace
- clone a fixture workspace
- evaluate a clone with a passing command
- evaluate a clone with a failing command
- apply a specialization pack

### 13.3 Golden Files

Use small fixture workspaces and expected manifest snapshots.

Golden file tests should avoid timestamps in hash-sensitive sections.

## 14. MVP Implementation Plan

### Milestone 1: Manifest Inspection

- Create package skeleton.
- Implement file scanning and exclusions.
- Implement file classification.
- Implement stable manifest hashing.
- Add `inspect` command.
- Add tests.

### Milestone 2: Encoders

- Implement encoder interface and registry.
- Implement manifest JSON writer.
- Implement Markdown report encoder.
- Implement DNA codec.
- Add round-trip tests for DNA codec.

### Milestone 3: Local Clone

- Implement clone spec.
- Implement path safety.
- Implement copy-based clone materialization.
- Write clone metadata.
- Record lineage.
- Add tests.

### Milestone 4: Evaluation

- Implement command runner.
- Implement file checks.
- Implement readiness calculation.
- Update clone metadata and lineage.
- Add tests.

### Milestone 5: Specialization Packs

- Define pack format.
- Add one minimal built-in pack.
- Apply pack to clone.
- Add tests.

## 15. Migration From Existing Projects

### 15.1 Capability-Awareness Concepts

- capability profile
- base versus augmented confidence
- prerequisite/gap framing
- tool augmentation model

Do not directly reuse brittle local import structure.

### 15.2 Replication Concepts

- domain-specific cloning
- specialized tools
- MCP-style tool configuration
- DNA as optional codec
- documentation-driven self-description

Do not reuse lossy embedding-to-source reconstruction as the clone mechanism.

### 15.3 Lifecycle Concepts

- clone lifecycle state machine
- state snapshots
- state hashing
- validation phases
- service contract vocabulary
- operation status metadata

Do not bring in FastAPI, Redis, JWT, or Prometheus for MVP.

## 16. Future Design Extensions

### 16.1 Codex Thread Integration

Future versions may use Codex thread tools to:

- create clone threads
- delegate evaluation to subagents
- compare parent and clone behavior
- record thread IDs in lineage

### 16.2 API Server

The CLI modules should be pure enough that a FastAPI service can wrap them later.

Potential endpoints:

- `POST /inspect`
- `POST /encode`
- `POST /clone`
- `POST /evaluate`
- `GET /lineage`

### 16.3 Knowledge Store

Future versions may add vector-backed retrieval for:

- agent docs
- specialization packs
- evaluation history
- clone lineage search

### 16.4 UI

A future UI could show:

- manifest browser
- clone lineage graph
- evaluation results
- codec visualizations
- specialization pack manager

## 17. Open Technical Decisions

- Should the initial package be named `agentmitosis` or `agent_mitosis` on disk?
- Should artifact paths use `.agentmitosis` or `.agent-mitosis`?
- Should clone workspaces be created inside this repo by default or beside it?
- Should CLI commands be implemented with `argparse`, `click`, or `typer`?
- Should Pydantic be used immediately or deferred?
- What is the minimum useful behavior eval format?

## 18. Recommended Initial Choices

- Package name: `agentmitosis`
- Artifact directory: `.agentmitosis`
- Clone output directory: `agents/`
- CLI library: `argparse` for zero new dependencies
- Data model: dataclasses for MVP
- Canonical artifact: JSON manifest
- First specialization pack: `documentation`
- First evaluation command: detected `python -m pytest`, if tests exist

These choices minimize dependency churn and let the harness prove itself quickly.
