# AgentMitosis Artifact And Schema Specification

## 1. Purpose

This document defines the artifacts, schemas, hashing rules, path normalization rules, and versioning conventions for AgentMitosis.

The canonical artifact is the Agent Manifest. All cloning, encoding, evaluation, and lineage operations refer back to manifest hashes.

## 2. General Conventions

### 2.1 Format

- JSON artifacts must be UTF-8 encoded.
- JSON artifacts must use two-space indentation.
- Dictionary keys should be sorted when calculating hashes.
- Timestamps must use ISO 8601 UTC strings.
- Paths stored in artifacts must use POSIX-style `/` separators.

### 2.2 Schema Versioning

Every persisted artifact must include:

```json
{
  "schema_version": "0.1"
}
```

Versioning rules:

- Patch-compatible changes may add optional fields.
- Breaking changes must increment the minor version.
- Readers should ignore unknown fields.
- Writers should preserve known required fields.

### 2.3 Hashing

Hashes use SHA-256 hexadecimal strings.

Hashable payloads must be canonicalized by:

1. Removing volatile fields from hash input where specified.
2. Sorting dictionary keys.
3. Sorting list entries when order is not semantically meaningful.
4. Serializing with compact separators.
5. Encoding as UTF-8.

Volatile fields excluded from manifest hash:

- `created_at`
- `updated_at`
- `last_run_at`
- `manifest_hash`

File content hashes are always calculated from raw bytes.

## 3. Artifact Directory Layout

Parent workspace:

```text
.agentmitosis/
  config.json
  manifests/
    parent.manifest.json
  encodings/
    parent.manifest.json
    parent.manifest.md
    parent.dna.txt
  lineage/
    lineage.json
  runs/
    <run_id>.json
```

Clone workspace:

```text
agents/<clone_id>/
  .agentmitosis-clone.json
  <cloned files>
```

## 4. AgentManifest

### 4.1 Description

The Agent Manifest is the canonical structured representation of an inspected workspace.

### 4.2 Required Fields

```json
{
  "schema_version": "0.1",
  "artifact_type": "agent_manifest",
  "agent_name": "sample-agent",
  "workspace": ".",
  "created_at": "2026-07-07T00:00:00Z",
  "files": [],
  "dependencies": [],
  "commands": {},
  "capabilities": [],
  "tools": [],
  "summary": {},
  "manifest_hash": "..."
}
```

### 4.3 Field Definitions

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `schema_version` | string | yes | Artifact schema version |
| `artifact_type` | string | yes | Must be `agent_manifest` |
| `agent_name` | string | yes | Human-readable agent/project name |
| `workspace` | string | yes | Inspected workspace path |
| `created_at` | string | yes | UTC timestamp |
| `files` | array | yes | File inventory |
| `dependencies` | array | yes | Detected dependencies |
| `commands` | object | yes | Detected or configured commands |
| `capabilities` | array | yes | Capability profile |
| `tools` | array | yes | Detected or configured tools |
| `summary` | object | yes | Counts and high-level stats |
| `manifest_hash` | string | yes | SHA-256 hash of canonical manifest payload |

### 4.4 Example

```json
{
  "schema_version": "0.1",
  "artifact_type": "agent_manifest",
  "agent_name": "sample-agent",
  "workspace": ".",
  "created_at": "2026-07-07T00:00:00Z",
  "files": [
    {
      "path": "main.py",
      "kind": "source",
      "size_bytes": 9310,
      "sha256": "abc123",
      "included": true,
      "reason": "included"
    }
  ],
  "dependencies": [
    {
      "name": "pytest",
      "source": "requirements.txt",
      "specifier": ">=7.4.0",
      "category": "test"
    }
  ],
  "commands": {
    "test": ["python -m pytest"]
  },
  "capabilities": [
    {
      "name": "test_execution",
      "source": "dependency",
      "confidence": 0.9,
      "evidence": ["requirements.txt includes pytest"]
    }
  ],
  "tools": [],
  "summary": {
    "file_count": 35,
    "included_file_count": 35,
    "excluded_file_count": 0,
    "total_size_bytes": 100000
  },
  "manifest_hash": "..."
}
```

## 5. FileEntry

```json
{
  "path": "src/core/agent.py",
  "kind": "source",
  "size_bytes": 23978,
  "sha256": "...",
  "included": true,
  "reason": "included"
}
```

Valid `kind` values:

```text
source
test
docs
config
script
example
generated
secret
vendor
unknown
```

`included` indicates whether the file is eligible for clone materialization.

## 6. DependencyEntry

```json
{
  "name": "openai",
  "source": "requirements.txt",
  "specifier": ">=0.1.0",
  "category": "runtime"
}
```

Valid `category` values:

```text
runtime
test
dev
optional
unknown
```

## 7. CapabilityEntry

```json
{
  "name": "llm_integration",
  "source": "dependency",
  "confidence": 0.9,
  "evidence": ["requirements.txt includes openai"]
}
```

`confidence` is a deterministic heuristic score in MVP. It is not an LLM self-assessment unless explicitly marked in `source`.

Valid `source` examples:

```text
dependency
file_layout
configuration
documentation
user_declared
llm_assessed
```

## 8. ToolEntry

```json
{
  "name": "mcp-client",
  "kind": "mcp",
  "source": "examples/mcp_servers_config.json",
  "domains": ["computer vision"],
  "description": "External MCP tool configuration detected"
}
```

Valid `kind` values:

```text
local
mcp
codex
external
unknown
```

## 9. CloneSpec

### 9.1 Description

The clone spec describes how to materialize a child workspace.

### 9.2 Schema

```json
{
  "schema_version": "0.1",
  "artifact_type": "clone_spec",
  "clone_name": "child-agent",
  "source_workspace": ".",
  "output_workspace": "agents/child-agent",
  "parent_manifest_hash": "...",
  "include": ["**/*"],
  "exclude": [".git/**", ".venv/**", ".env"],
  "codec": null,
  "specialization": null,
  "evaluate": false,
  "created_at": "2026-07-07T00:00:00Z"
}
```

## 10. CloneMetadata

### 10.1 Description

Clone metadata is written inside each clone workspace as `.agentmitosis-clone.json`.

### 10.2 Schema

```json
{
  "schema_version": "0.1",
  "artifact_type": "clone_metadata",
  "clone_id": "child-agent",
  "parent_workspace": ".",
  "clone_workspace": "agents/child-agent",
  "parent_manifest_hash": "...",
  "clone_manifest_hash": "...",
  "created_at": "2026-07-07T00:00:00Z",
  "updated_at": "2026-07-07T00:00:00Z",
  "status": "completed",
  "specializations": [],
  "evaluation": {
    "readiness": "not_evaluated",
    "latest_result_path": null
  }
}
```

Valid `status` values:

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

## 11. EncodedArtifact

### 11.1 Description

Encoded artifacts represent manifests or selected manifest payloads in a codec-specific format.

### 11.2 JSON Metadata Envelope

For codecs that can store JSON metadata:

```json
{
  "schema_version": "0.1",
  "artifact_type": "encoded_artifact",
  "codec": "dna",
  "codec_version": "0.1",
  "source_artifact_type": "agent_manifest",
  "source_manifest_hash": "...",
  "created_at": "2026-07-07T00:00:00Z",
  "reversible": true,
  "payload": "ACGT..."
}
```

### 11.3 DNA Text Format

For `.dna.txt`:

```text
AGENTMITOSIS-DNA v0.1
source_manifest_hash=<hash>
payload_encoding=json-bytes-2bit
---
ACGTACGT...
```

DNA decode must validate:

- header exists
- codec version is supported
- payload contains only `A`, `C`, `G`, `T`
- decoded payload is valid JSON

## 12. EvaluationResult

```json
{
  "schema_version": "0.1",
  "artifact_type": "evaluation_result",
  "clone_id": "child-agent",
  "clone_workspace": "agents/child-agent",
  "started_at": "2026-07-07T00:00:00Z",
  "completed_at": "2026-07-07T00:00:10Z",
  "readiness": "ready",
  "command_results": [
    {
      "command": "python -m pytest",
      "cwd": "agents/child-agent",
      "exit_code": 0,
      "duration_seconds": 4.2,
      "stdout": "...",
      "stderr": "",
      "timed_out": false
    }
  ],
  "checks": [
    {
      "name": "clone_metadata_exists",
      "status": "passed",
      "message": ".agentmitosis-clone.json exists"
    }
  ],
  "warnings": []
}
```

Valid readiness values:

```text
ready
ready_with_warnings
failed
not_evaluated
```

## 13. Lineage Store

### 13.1 File

```text
.agentmitosis/lineage/lineage.json
```

### 13.2 Schema

```json
{
  "schema_version": "0.1",
  "artifact_type": "lineage_store",
  "entries": [
    {
      "clone_id": "child-agent",
      "parent_workspace": ".",
      "clone_workspace": "agents/child-agent",
      "parent_manifest_hash": "...",
      "clone_manifest_hash": "...",
      "created_at": "2026-07-07T00:00:00Z",
      "updated_at": "2026-07-07T00:00:00Z",
      "status": "completed",
      "specializations": [],
      "evaluation_readiness": "ready"
    }
  ]
}
```

`clone_id` must be unique within the lineage store.

## 14. Run Artifact

Run artifacts are written to `.agentmitosis/runs/`.

```json
{
  "schema_version": "0.1",
  "artifact_type": "run",
  "run_id": "20260707T120000-inspect",
  "command": "inspect",
  "started_at": "2026-07-07T12:00:00Z",
  "completed_at": "2026-07-07T12:00:01Z",
  "status": "completed",
  "inputs": {},
  "outputs": {},
  "errors": []
}
```

## 15. Path Normalization

Artifact paths must:

- be relative to the relevant workspace when practical
- use `/` separators
- not include drive letters unless absolute paths are explicitly required
- not include `..` segments after normalization

Examples:

```text
src/core/agent.py
docs/AGENTMITOSIS_BRD.md
agents/child-agent
```

## 16. Required Validation Rules

- `schema_version` must exist.
- `artifact_type` must exist.
- file entries must include `path`, `kind`, `sha256`, and `included`.
- clone output must not equal source workspace.
- clone output must not already exist for MVP.
- DNA payload must only contain `A`, `C`, `G`, and `T`.
- lineage entries must reference parent manifest hash.

## 17. Backward Compatibility

MVP readers should:

- reject missing required fields
- ignore unknown optional fields
- report unsupported schema versions clearly
- avoid silently rewriting artifacts unless requested by a command
