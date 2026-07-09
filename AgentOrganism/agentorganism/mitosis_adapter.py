from __future__ import annotations
import json, sys
from dataclasses import dataclass
from pathlib import Path
@dataclass
class ManifestRef: manifest_path: str; manifest_hash: str; workspace: str
@dataclass
class CloneRef: clone_id: str; clone_workspace: str; metadata_path: str; parent_manifest_hash: str|None=None; clone_manifest_hash: str|None=None; lineage_path: str|None=None
@dataclass
class EvaluationRefResult: readiness: str; evaluation_path: str|None; evidence: list[str]
class MitosisAdapter:
    def inspect(self, workspace: Path): raise NotImplementedError
    def clone(self, source: Path, name: str, specialization: str|None=None): raise NotImplementedError
    def evaluate(self, clone: Path, commands: list[str]|None=None): raise NotImplementedError
    def lineage(self): raise NotImplementedError
class FakeMitosisAdapter(MitosisAdapter):
    def __init__(self, readiness="ready", fail_clone=False): self.readiness=readiness; self.fail_clone=fail_clone; self.calls=[]
    def inspect(self, workspace: Path): self.calls.append(("inspect",str(workspace))); return ManifestRef(".agentmitosis/manifests/parent.manifest.json","fake-parent-hash",str(workspace))
    def clone(self, source: Path, name: str, specialization: str|None=None):
        self.calls.append(("clone",str(source),name,specialization))
        if self.fail_clone: raise RuntimeError("fake clone failed")
        ws=Path(source)/".agentorganism"/"agents"/name; ws.mkdir(parents=True,exist_ok=True); meta=ws/".agentmitosis-clone.json"; meta.write_text("{}\n",encoding="utf-8")
        return CloneRef(name,str(ws),str(meta),"fake-parent-hash","fake-clone-hash",".agentmitosis/lineage/lineage.json")
    def evaluate(self, clone: Path, commands: list[str]|None=None): self.calls.append(("evaluate",str(clone),commands)); return EvaluationRefResult(self.readiness,str(Path(clone)/".agentmitosis"/"evaluation"/"latest.json"),[f"fake evaluation {self.readiness}"])
    def lineage(self): self.calls.append(("lineage",)); return {"entries":[]}
class RealMitosisAdapter(MitosisAdapter):
    def __init__(self, organism_workspace: Path, agentmitosis_path: str|None=None):
        self.organism_workspace=organism_workspace.resolve(); self.agentmitosis_path=agentmitosis_path or str(self.organism_workspace.parent/"AgentMitosis")
        if self.agentmitosis_path not in sys.path: sys.path.insert(0,self.agentmitosis_path)
    def inspect(self, workspace: Path):
        from agentmitosis.inspector import inspect_workspace
        m=inspect_workspace(workspace); return ManifestRef("",m.manifest_hash,str(workspace))
    def clone(self, source: Path, name: str, specialization: str|None=None):
        from agentmitosis.cloning import materialize_clone
        from agentmitosis.inspector import inspect_workspace
        m=inspect_workspace(source); out=self.organism_workspace.parent/"AgentOrganism-agents"; lineage=self.organism_workspace/".agentorganism"/"agentmitosis-lineage.json"
        metadata=materialize_clone(source,m,name,out,lineage)
        clone_path=Path(metadata.clone_workspace)
        return CloneRef(metadata.clone_id,str(clone_path),str(clone_path/".agentmitosis-clone.json"),metadata.parent_manifest_hash,metadata.clone_manifest_hash,str(lineage))
    def evaluate(self, clone: Path, commands: list[str]|None=None):
        from agentmitosis.evaluation import evaluate_clone
        lineage=self.organism_workspace/".agentorganism"/"agentmitosis-lineage.json"; commands = commands or ["python -m compileall -q ."]; result=evaluate_clone(Path(clone),commands=commands,skip_commands=False,lineage_path=lineage)
        return EvaluationRefResult(result.readiness,str(Path(clone)/".agentmitosis"/"evaluation"/"latest.json"),[f"AgentMitosis readiness {result.readiness}"])
    def lineage(self):
        p=self.organism_workspace/".agentorganism"/"agentmitosis-lineage.json"; return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"entries":[]}
