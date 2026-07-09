from agentmitosis.hashing import canonical_json, manifest_hash


def test_canonical_json_stable_ordering():
    assert canonical_json({"b": 1, "a": 2}) == canonical_json({"a": 2, "b": 1})


def test_manifest_hash_ignores_volatile_fields():
    one = {"artifact_type": "agent_manifest", "created_at": "a", "manifest_hash": "x", "files": []}
    two = {"artifact_type": "agent_manifest", "created_at": "b", "manifest_hash": "y", "files": []}
    assert manifest_hash(one) == manifest_hash(two)
