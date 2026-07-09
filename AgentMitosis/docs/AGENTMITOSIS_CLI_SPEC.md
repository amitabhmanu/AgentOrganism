# AgentMitosis CLI Specification

## 1. Purpose

This document defines the command-line interface for the AgentMitosis MVP.

The CLI should be predictable, scriptable, and safe. It should write detailed artifacts to disk and print concise human-readable summaries.

## 2. Invocation

Preferred local invocation:

```bash
python -m agentmitosis <command> [options]
```

Future installed invocation:

```bash
agentmitosis <command> [options]
```

## 3. Global Options

```text
--workspace PATH       Source workspace. Default: current directory.
--config PATH          Optional config file. Default: .agentmitosis/config.json.
--verbose              Print detailed progress.
--quiet                Print only errors and final artifact paths.
--no-color             Disable terminal colors if added later.
--version              Print version.
--help                 Show help.
```

Global option precedence:

1. command-specific flags
2. global flags
3. config file
4. built-in defaults

## 4. Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | General failure |
| `2` | Invalid CLI usage |
| `3` | Validation failure |
| `4` | Safety/path violation |
| `5` | Evaluation failed |

## 5. Command: `inspect`

### 5.1 Purpose

Inspect a workspace and write an Agent Manifest.

### 5.2 Usage

```bash
python -m agentmitosis inspect [options]
```

### 5.3 Options

```text
--workspace PATH       Workspace to inspect. Default: current directory.
--output PATH          Manifest output path.
--include PATTERN      Include glob pattern. Can be repeated.
--exclude PATTERN      Exclude glob pattern. Can be repeated.
--name NAME            Agent/project name override.
--no-default-excludes  Disable built-in exclude patterns.
```

Default output:

```text
.agentmitosis/manifests/parent.manifest.json
```

### 5.4 Behavior

The command shall:

1. Resolve the workspace path.
2. Validate the workspace exists.
3. Scan files with exclude rules.
4. Classify files.
5. Calculate file hashes.
6. Detect dependencies and commands.
7. Infer deterministic capabilities.
8. Write manifest JSON.
9. Write a run artifact.

### 5.5 Success Output

Example:

```text
Inspection completed
Workspace: C:\Users\Amitabh\projects\sample-agent
Files included: 35
Manifest: .agentmitosis/manifests/parent.manifest.json
Manifest hash: abc123...
```

### 5.6 Errors

| Condition | Exit Code |
| --- | --- |
| Workspace does not exist | `3` |
| Output path is invalid | `4` |
| File read failure for non-critical file | `0` with warning |
| Manifest write failure | `1` |

## 6. Command: `encode`

### 6.1 Purpose

Encode an Agent Manifest using a selected codec.

### 6.2 Usage

```bash
python -m agentmitosis encode --codec CODEC [options]
```

### 6.3 Options

```text
--codec CODEC          Required. One of manifest, markdown, dna.
--manifest PATH        Manifest input path.
--output PATH          Encoded artifact output path.
--decode PATH          Decode an encoded artifact where supported.
--list-codecs          List available codecs.
```

Default manifest:

```text
.agentmitosis/manifests/parent.manifest.json
```

Default outputs:

```text
.agentmitosis/encodings/parent.manifest.json
.agentmitosis/encodings/parent.manifest.md
.agentmitosis/encodings/parent.dna.txt
```

### 6.4 Behavior

The command shall:

1. Load the manifest.
2. Resolve encoder by codec name.
3. Encode the manifest or selected manifest payload.
4. Write the encoded artifact.
5. Write a run artifact.

If `--decode` is supplied:

1. Load encoded artifact.
2. Validate codec supports decoding.
3. Decode payload.
4. Write or print decoded JSON.

### 6.5 Success Output

```text
Encoding completed
Codec: dna
Source manifest hash: abc123...
Artifact: .agentmitosis/encodings/parent.dna.txt
Reversible: true
```

### 6.6 Errors

| Condition | Exit Code |
| --- | --- |
| Missing `--codec` | `2` |
| Unknown codec | `3` |
| Manifest missing | `3` |
| Decode requested for non-reversible codec | `3` |
| Artifact write failure | `1` |

## 7. Command: `clone`

### 7.1 Purpose

Materialize a child workspace from a source workspace and manifest.

### 7.2 Usage

```bash
python -m agentmitosis clone --name NAME [options]
```

### 7.3 Options

```text
--name NAME            Required. Clone name.
--workspace PATH       Source workspace. Default: current directory.
--manifest PATH        Existing parent manifest path.
--output-dir PATH      Directory that will contain clone. Default: agents.
--include PATTERN      Include glob pattern. Can be repeated.
--exclude PATTERN      Exclude glob pattern. Can be repeated.
--codec CODEC          Optional codec to create during clone.
--specialize PACK      Optional specialization pack to apply.
--evaluate             Run evaluation after clone creation.
```

Default clone path:

```text
agents/<name>
```

### 7.4 Behavior

The command shall:

1. Validate clone name.
2. Resolve source workspace.
3. Load existing manifest or run inspection.
4. Build clone spec.
5. Validate output path.
6. Fail if output path already exists.
7. Create clone directory.
8. Copy included files.
9. Write `.agentmitosis-clone.json`.
10. Inspect clone and compute clone manifest hash.
11. Update lineage store.
12. Optionally apply specialization.
13. Optionally run evaluation.

### 7.5 Success Output

```text
Clone completed
Clone: child-agent
Path: agents/child-agent
Parent manifest hash: abc123...
Clone manifest hash: def456...
Metadata: agents/child-agent/.agentmitosis-clone.json
```

### 7.6 Errors

| Condition | Exit Code |
| --- | --- |
| Missing `--name` | `2` |
| Invalid clone name | `3` |
| Output path already exists | `4` |
| Output path overlaps source | `4` |
| File copy failure | `1` |
| Evaluation failure with `--evaluate` | `5` |

## 8. Command: `specialize`

### 8.1 Purpose

Apply a specialization pack to an existing clone.

### 8.2 Usage

```bash
python -m agentmitosis specialize --clone PATH --pack PACK
```

### 8.3 Options

```text
--clone PATH           Required. Clone workspace path.
--pack PACK            Specialization pack name.
--domain DOMAIN        Domain name alias for pack selection.
--packs-dir PATH       Additional pack directory.
--dry-run              Show planned changes without writing.
```

At least one of `--pack` or `--domain` is required.

### 8.4 Behavior

The command shall:

1. Load clone metadata.
2. Resolve specialization pack.
3. Validate pack structure.
4. Apply pack files/instructions/evals.
5. Update clone metadata.
6. Update lineage store.

### 8.5 Success Output

```text
Specialization applied
Clone: agents/child-agent
Pack: documentation
Files written: 1
Metadata updated: agents/child-agent/.agentmitosis-clone.json
```

### 8.6 Errors

| Condition | Exit Code |
| --- | --- |
| Clone metadata missing | `3` |
| Pack not found | `3` |
| Pack validation failed | `3` |
| Would overwrite file | `4` |
| Write failure | `1` |

## 9. Command: `evaluate`

### 9.1 Purpose

Run checks and verification commands against a clone workspace.

### 9.2 Usage

```bash
python -m agentmitosis evaluate --clone PATH [options]
```

### 9.3 Options

```text
--clone PATH           Required. Clone workspace path.
--command COMMAND      Command to run. Can be repeated.
--timeout SECONDS      Command timeout. Default: 120.
--skip-commands        Run only static checks.
--output PATH          Evaluation result output path.
```

Default output:

```text
<clone>/.agentmitosis/evaluation/latest.json
```

### 9.4 Behavior

The command shall:

1. Load clone metadata.
2. Run static checks.
3. Resolve verification commands.
4. Run commands from clone workspace.
5. Capture stdout, stderr, exit code, timeout, and duration.
6. Compute readiness.
7. Write evaluation result.
8. Update clone metadata and lineage.

### 9.5 Readiness Rules

```text
ready               all required checks and commands pass
ready_with_warnings checks pass but warnings exist
failed              any required check or command fails
not_evaluated       no checks or commands were run
```

### 9.6 Success Output

```text
Evaluation completed
Clone: agents/child-agent
Readiness: ready
Commands passed: 1
Commands failed: 0
Result: agents/child-agent/.agentmitosis/evaluation/latest.json
```

If readiness is `failed`, command exits with code `5`.

## 10. Command: `lineage`

### 10.1 Purpose

Show known parent-child clone lineage.

### 10.2 Usage

```bash
python -m agentmitosis lineage [options]
```

### 10.3 Options

```text
--store PATH           Lineage store path.
--json                 Print raw JSON.
--clone NAME           Filter to a clone ID.
```

Default store:

```text
.agentmitosis/lineage/lineage.json
```

### 10.4 Behavior

The command shall:

1. Load lineage store.
2. Filter if requested.
3. Print summary or JSON.

### 10.5 Success Output

```text
Clone ID      Status      Readiness   Specializations
child-agent   completed   ready       documentation
```

If no lineage exists:

```text
No lineage entries found.
```

Exit code remains `0`.

## 11. Common Error Format

Human-readable errors:

```text
Error: output path already exists: agents/child-agent
Hint: choose a different --name or remove the existing directory manually.
```

Verbose mode should include exception details where useful.

## 12. Artifact Write Rules

- Create `.agentmitosis` directories as needed.
- Do not overwrite clone directories.
- Do not overwrite existing encoded artifacts unless output path is explicitly supplied.
- Prefer deterministic filenames for latest artifacts.
- Run artifacts may always create new timestamped files.

## 13. Examples

### 13.1 Inspect Current Repository

```bash
python -m agentmitosis inspect
```

### 13.2 Encode Manifest As DNA

```bash
python -m agentmitosis encode --codec dna
```

### 13.3 Create A Clone

```bash
python -m agentmitosis clone --name child-agent
```

### 13.4 Create And Evaluate A Clone

```bash
python -m agentmitosis clone --name child-agent --evaluate
```

### 13.5 Apply Specialization

```bash
python -m agentmitosis specialize --clone agents/child-agent --pack documentation
```

### 13.6 Show Lineage

```bash
python -m agentmitosis lineage
```

## 14. MVP Help Text Outline

Top-level help should show:

```text
AgentMitosis - inspect, clone, specialize, evaluate, and track agent workspaces.

Commands:
  inspect      Inspect a workspace and write an agent manifest.
  encode       Encode a manifest with a selected codec.
  clone        Create a child workspace from a manifest.
  specialize   Apply a specialization pack to a clone.
  evaluate     Run verification checks against a clone.
  lineage      Show clone lineage.
```

## 15. Compatibility Notes

- Commands must work on Windows PowerShell.
- Artifact paths should use POSIX separators internally.
- Shell command execution should avoid shell-specific syntax in generated defaults.
- Default test command should be `python -m pytest`, not `pytest`, for portability.
