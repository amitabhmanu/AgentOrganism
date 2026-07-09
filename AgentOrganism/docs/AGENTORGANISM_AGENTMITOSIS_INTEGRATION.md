# AgentOrganism And AgentMitosis Integration

## 1. Purpose

This document defines how AgentOrganism integrates with AgentMitosis.

AgentOrganism must depend on AgentMitosis for cloning capability without duplicating clone internals.

## 2. Responsibility Boundary

| Concern | Owner |
| --- | --- |
| Workspace inspection | AgentMitosis |
| Manifest hashing | AgentMitosis |
| Encoding and DNA codec | AgentMitosis |
| Clone materialization | AgentMitosis |
| Clone specialization packs | AgentMitosis |
| Clone evaluation | AgentMitosis |
| Clone lineage | AgentMitosis |
| Stem self-model | AgentOrganism |
| Agent registry | AgentOrganism |
| Capability contracts | AgentOrganism |
| Task routing | AgentOrganism |
| Workflow organs | AgentOrganism |
| Organism memory | AgentOrganism |
| Agent health and load | AgentOrganism |

## 3. Adapter Interface

AgentOrganism talks to AgentMitosis through an adapter.

```python
class MitosisAdapter:
    def inspect(self, workspace: Path) -> ManifestRef:
        ...

    def clone(self, source: Path, name: str, specialization: str | None) -> CloneRef:
        ...

    def evaluate(self, clone: Path, commands: list[str] | None = None) -> EvaluationRef:
        ...

    def lineage(self) -> LineageSnapshot:
        ...
```

## 4. Reference Models

### ManifestRef

```json
{
  "manifest_path": ".agentmitosis/manifests/parent.manifest.json",
  "manifest_hash": "sha256...",
  "workspace": "."
}
```

### CloneRef

```json
{
  "clone_id": "documentation-agent-01",
  "clone_workspace": "agents/documentation-agent-01",
  "metadata_path": "agents/documentation-agent-01/.agentmitosis-clone.json",
  "parent_manifest_hash": "sha256...",
  "clone_manifest_hash": "sha256..."
}
```

### EvaluationRef

```json
{
  "readiness": "ready",
  "evaluation_path": "agents/documentation-agent-01/.agentmitosis/evaluation/latest.json",
  "evidence": ["evaluation command passed"]
}
```

### LineageSnapshot

```json
{
  "lineage_path": ".agentmitosis/lineage/lineage.json",
  "entries": []
}
```

## 5. Fake Adapter

The fake adapter is required for automated tests.

Capabilities:

- deterministic inspect result
- deterministic clone result
- configurable readiness
- records calls for assertions
- can simulate failures
- can simulate long-running evaluation

Example test configuration:

```json
{
  "clone_readiness": "ready",
  "fail_clone": false,
  "evaluation_delay_seconds": 0
}
```

## 6. Real Adapter

The real adapter should first support direct Python imports from AgentMitosis.

Expected imports:

```python
from agentmitosis.inspector import inspect_workspace
from agentmitosis.cloning import materialize_clone
from agentmitosis.evaluation import evaluate_clone
```

The adapter should translate AgentMitosis objects into AgentOrganism reference models. AgentOrganism should not depend directly on every AgentMitosis dataclass.

## 7. Differentiation Flow

```text
AgentOrganism differentiate
  -> validate role
  -> validate governance
  -> adapter.inspect(source)
  -> adapter.clone(source, name, specialization)
  -> adapter.evaluate(clone)
  -> validate readiness
  -> create capability contract
  -> register agent
```

## 8. Registration Policy

A clone can become a registered specialized agent only if:

- clone workspace exists
- clone metadata exists
- evaluation result exists
- readiness is accepted by governance
- role contract validates
- lineage reference exists

Default accepted readiness:

```text
ready
```

Optional policy may accept:

```text
ready_with_warnings
```

## 9. Failure Handling

### Clone Failure

Behavior:

- record differentiation attempt as failed
- do not register agent
- leave AgentMitosis artifacts intact
- report recovery guidance

### Evaluation Failure

Behavior:

- record differentiation attempt as rejected
- do not register as ready
- optionally register as quarantined in future versions

### AgentMitosis Unavailable

Behavior:

- self-model records `agentmitosis_available=false`
- differentiation exits non-zero
- router records missing differentiation capability

## 10. Artifact Cross-References

AgentOrganism registry records should store references, not copies of all AgentMitosis internals.

Required references:

- clone ID
- clone workspace
- clone metadata path
- lineage path
- evaluation path
- manifest hash references

## 11. Version Compatibility

MVP compatibility assumptions:

- AgentMitosis package name is `agentmitosis`.
- AgentMitosis artifact directory is `.agentmitosis`.
- Clone metadata file is `.agentmitosis-clone.json`.
- Evaluation result is under `.agentmitosis/evaluation/latest.json`.
- Lineage store is `.agentmitosis/lineage/lineage.json`.

AgentOrganism should fail clearly if these assumptions are not met.

## 12. Test Requirements

Automated:

- fake adapter success path
- fake adapter clone failure
- fake adapter evaluation failure
- registration policy accepts ready
- registration policy rejects failed
- lineage reference is stored

Manual:

- differentiate documentation agent using real AgentMitosis
- differentiate testing agent using real AgentMitosis
- run quality-review using registered agents

