# AgentMitosis MVP Implementation Plan

## 1. Purpose

This document defines the first implementation plan for AgentMitosis. It translates the BRD and solution design into a staged build plan with concrete tasks, acceptance criteria, tests, and deferred work.

The MVP goal is to produce a local-first Codex harness that can:

```text
inspect -> encode -> clone -> evaluate -> record lineage
```

Specialization support should be scaffolded, but only a minimal pack implementation is required for the first version.

## 2. MVP Principles

- Build the smallest reliable harness first.
- Use deterministic filesystem operations.
- Use standard library dependencies where possible.
- Keep source code cloning separate from optional encoding.
- Exclude secrets and generated files by default.
- Write artifacts that are easy to inspect by hand.
- Add tests as each module lands.

## 3. MVP Scope

### 3.1 Included

- `agentmitosis` Python package.
- CLI via `python -m agentmitosis`.
- Workspace inspection.
- File classification.
- File hashing.
- Manifest generation.
- Manifest hash calculation.
- JSON manifest artifact.
- Markdown encoding.
- DNA encoding and decoding of selected manifest payload.
- Copy-based clone materialization.
- Clone metadata file.
- Lineage store.
- Command-based evaluation.
- Basic path safety.
- Tests for inspect, encode, clone, evaluate, and lineage.

### 3.2 Deferred

- FastAPI service.
- Redis, vector stores, or database persistence.
- JWT or RBAC.
- Web UI.
- Codex thread creation.
- Subagent orchestration.
- LLM-based confidence scoring.
- Automatic dependency installation.
- Destructive overwrite or force-delete flows.
- Rich behavior evals.
- Full specialization pack marketplace.

## 4. Implementation Milestones

## Milestone 1: Package Skeleton And Models

### Objective

Create the package structure and core dataclasses used by later milestones.

### Files To Add

```text
agentmitosis/
  __init__.py
  __main__.py
  cli.py
  models.py
  hashing.py
  safety.py
tests/
  test_agentmitosis_models.py
  test_agentmitosis_hashing.py
  test_agentmitosis_safety.py
```

### Tasks

- Create package directory.
- Add version constant.
- Add dataclasses for:
  - `FileEntry`
  - `DependencyEntry`
  - `CapabilityEntry`
  - `ToolEntry`
  - `AgentManifest`
  - `CloneSpec`
  - `CloneMetadata`
  - `CommandResult`
  - `EvaluationResult`
  - `LineageEntry`
  - `EncodedArtifact`
- Implement JSON serialization helpers.
- Implement canonical JSON helper.
- Implement SHA-256 hashing helper.
- Implement basic path validation helpers.
- Add minimal CLI shell with help output.

### Acceptance Criteria

- `python -m agentmitosis --help` works.
- Models serialize to JSON-compatible dictionaries.
- Canonical JSON output is stable across repeated calls.
- Path safety rejects clone output equal to the source workspace.
- Unit tests pass for models, hashing, and safety.

### Tests

- Dataclass to/from dict round trip.
- Manifest hash ignores volatile `created_at` when requested.
- Path validation accepts a normal `agents/child` path.
- Path validation rejects parent/source overlap.

## Milestone 2: Workspace Inspector

### Objective

Generate a deterministic manifest from a target workspace.

### Files To Add

```text
agentmitosis/
  inspector.py
  classifier.py
  config.py
tests/
  test_agentmitosis_inspector.py
fixtures/
  sample_agent/
```

### Tasks

- Implement default exclude patterns.
- Walk workspace recursively.
- Skip directories and files by pattern.
- Classify files by path and extension.
- Calculate file sizes and hashes.
- Detect dependency files.
- Detect likely verification commands.
- Detect basic capabilities from dependencies and file layout.
- Build `AgentManifest`.
- Add `inspect` CLI command.
- Write manifest to `.agentmitosis/manifests/parent.manifest.json` by default.
- Record an inspect run artifact.

### Acceptance Criteria

- `python -m agentmitosis inspect --workspace .` writes a manifest.
- Manifest contains sorted file entries.
- `.env`, `.git`, `.venv`, caches, and `__pycache__` are excluded.
- Manifest hash is stable across repeated inspection when file contents do not change.
- Test command is inferred when tests exist.

### Tests

- Inspector scans fixture workspace.
- Inspector excludes secrets and generated files.
- File kinds are classified correctly.
- Dependency detection finds `requirements.txt`.
- Command detection finds `python -m pytest`.
- Manifest hash is deterministic.

## Milestone 3: Encoder Registry And Codecs

### Objective

Support configurable encoders, including canonical JSON, Markdown, and metaphorical DNA.

### Files To Add

```text
agentmitosis/
  encoders/
    __init__.py
    base.py
    registry.py
    manifest.py
    markdown.py
    dna.py
tests/
  test_agentmitosis_encoders.py
```

### Tasks

- Define encoder interface.
- Implement encoder registry.
- Implement `manifest` encoder.
- Implement `markdown` encoder.
- Implement `dna` encoder.
- Implement DNA decode for encoded payload.
- Add `encode` CLI command.
- Write artifacts to `.agentmitosis/encodings/`.
- Include codec metadata and source manifest hash.

### Acceptance Criteria

- `python -m agentmitosis encode --codec manifest` writes JSON.
- `python -m agentmitosis encode --codec markdown` writes Markdown.
- `python -m agentmitosis encode --codec dna` writes DNA text.
- DNA codec can decode its payload back to the encoded selected manifest fields.
- Unknown codec returns a clear error and non-zero exit.

### Tests

- Registry resolves built-in encoders.
- Markdown encoder includes manifest summary and file counts.
- DNA byte-to-base mapping round trips.
- Encoded artifacts include source manifest hash.
- Unknown codec raises a useful exception.

## Milestone 4: Clone Materialization

### Objective

Create a child workspace from a manifest and clone spec.

### Files To Add

```text
agentmitosis/
  cloning.py
  workspace.py
tests/
  test_agentmitosis_cloning.py
```

### Tasks

- Build `CloneSpec` from CLI args and manifest.
- Validate clone name.
- Validate clone output path.
- Fail if output path already exists.
- Copy included files from parent to clone.
- Preserve relative paths.
- Write `.agentmitosis-clone.json`.
- Inspect clone after materialization.
- Update clone metadata with clone manifest hash.
- Update lineage store.
- Add `clone` CLI command.

### Acceptance Criteria

- `python -m agentmitosis clone --name child-agent` creates `agents/child-agent`.
- Clone includes selected project files.
- Clone excludes secret/generated files.
- Clone metadata includes parent manifest hash.
- Parent workspace remains unchanged except `.agentmitosis` artifacts.
- Existing output path causes a clear failure.

### Tests

- Clone fixture workspace into temp output.
- Metadata file is written.
- Existing clone output is rejected.
- Secret files are not copied.
- Parent/clone manifest linkage is recorded.

## Milestone 5: Evaluation

### Objective

Run verification checks against a clone and record readiness.

### Files To Add

```text
agentmitosis/
  evaluation.py
tests/
  test_agentmitosis_evaluation.py
```

### Tasks

- Implement command runner with timeout.
- Implement file existence checks.
- Implement manifest diff check.
- Infer verification commands from clone manifest.
- Add `evaluate` CLI command.
- Update clone metadata with evaluation result.
- Update lineage with readiness status.

### Acceptance Criteria

- `python -m agentmitosis evaluate --clone agents/child-agent` runs configured checks.
- Passing commands produce `ready`.
- Failing commands produce `failed`.
- Missing optional commands produce `ready_with_warnings` or `not_evaluated`.
- Evaluation results include stdout, stderr, exit code, and duration.

### Tests

- Passing command result.
- Failing command result.
- Timeout behavior.
- Readiness calculation.
- Clone metadata update.

## Milestone 6: Minimal Specialization Support

### Objective

Add a basic specialization pack mechanism.

### Files To Add

```text
agentmitosis/
  specialization.py
  packs/
    README.md
    documentation/
      pack.json
      instructions.md
tests/
  test_agentmitosis_specialization.py
```

### Tasks

- Define specialization pack layout.
- Load `pack.json`.
- Apply pack instructions to clone.
- Write pack-applied metadata.
- Add `specialize` CLI command.
- Add one built-in `documentation` pack.

### Acceptance Criteria

- `python -m agentmitosis specialize --clone agents/child-agent --pack documentation` works.
- Clone metadata records applied specialization.
- Pack instructions are copied or rendered into clone docs.
- Re-applying the same pack does not duplicate metadata.

### Tests

- Pack loading.
- Pack application.
- Duplicate pack detection.
- Missing pack error.

## Milestone 7: Lineage CLI

### Objective

Expose lineage history through a simple command.

### Files To Add

```text
agentmitosis/
  lineage.py
tests/
  test_agentmitosis_lineage.py
```

### Tasks

- Implement lineage store.
- Append lineage entries after clone/evaluation/specialization.
- Add `lineage` CLI command.
- Print table-like summary.

### Acceptance Criteria

- `python -m agentmitosis lineage` shows known clones.
- Entries include clone ID, status, readiness, parent hash, clone hash, and specializations.
- Missing lineage store is handled gracefully.

### Tests

- Create lineage store.
- Append entry.
- Update entry.
- Render summary.

## 5. Implementation Order

Recommended order:

1. Models, hashing, safety.
2. Inspector.
3. Manifest and Markdown encoders.
4. DNA encoder.
5. Clone materialization.
6. Lineage store.
7. Evaluation.
8. Minimal specialization.
9. CLI polish.
10. Documentation updates.

## 6. Test Command

Use the existing pytest setup:

```bash
python -m pytest
```

If the current repository tests are stale, AgentMitosis tests should be runnable independently by path:

```bash
python -m pytest tests/test_agentmitosis_*.py
```

## 7. Definition Of Done For MVP

MVP is complete when:

- The package can inspect this repository.
- The package can write a stable manifest.
- The package can encode that manifest as Markdown and DNA.
- The package can create a clone workspace.
- The package can evaluate the clone.
- The package can show lineage.
- Unit and integration tests for the new package pass.
- Documentation reflects the implemented CLI and artifact layout.

## 8. Known Risks

| Risk | Mitigation |
| --- | --- |
| Existing tests in this repo may be stale | Add focused AgentMitosis tests and run by path |
| Clone output may become large | Exclude vendor/generated directories by default |
| Path handling differs across Windows and POSIX | Normalize artifact paths to POSIX style and test on Windows paths |
| DNA codec scope may balloon | Encode selected manifest payload only |
| CLI may become cluttered | Keep MVP commands small and add advanced flags later |

## 9. Post-MVP Backlog

- LLM-assisted capability assessment.
- Behavior eval DSL.
- Rich specialization packs.
- Codex thread integration.
- API service wrapper.
- Streamlit lineage browser.
- Manifest diff command.
- Codec plugin loading.
- Package publishing.
