from agentmitosis.models import AgentManifest, FileEntry


def test_model_serialization_round_trip_shape():
    manifest = AgentManifest("agent", ".", "now", files=[FileEntry("main.py", "source", 1, "abc")])
    data = manifest.to_dict()
    assert data["artifact_type"] == "agent_manifest"
    assert data["files"][0]["path"] == "main.py"
