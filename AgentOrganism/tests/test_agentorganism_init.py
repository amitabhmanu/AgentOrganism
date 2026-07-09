from agentorganism.init import initialize
from agentorganism.jsonio import read_json
from agentorganism.paths import organism_dir
from agentorganism.self_model import write_self_model

def test_init_creates_artifacts(tmp_path):
    initialize(tmp_path,force=True); org=organism_dir(tmp_path)
    assert (org/"organism.json").exists(); assert (org/"governance.json").exists(); assert (org/"registry"/"agents.json").exists(); assert (org/"stem.self-model.json").exists()

def test_self_model_has_roles_and_limitations(tmp_path):
    initialize(tmp_path,force=True); model=write_self_model(tmp_path)
    assert "documentation" in model.known_roles and model.limitations
    assert "quality-review" in read_json(organism_dir(tmp_path)/"stem.self-model.json")["known_organs"]
