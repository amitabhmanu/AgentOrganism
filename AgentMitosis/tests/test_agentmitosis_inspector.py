from pathlib import Path
from agentmitosis.classifier import classify_file, should_exclude
from agentmitosis.inspector import inspect_workspace

FIXTURE = Path(__file__).parent / "fixtures" / "sample_agent"


def test_classify_file():
    assert classify_file("main.py") == "source"
    assert classify_file("tests/test_main.py") == "test"
    assert classify_file("README.md") == "docs"


def test_default_excludes():
    assert should_exclude(".env")[0]
    assert should_exclude(".git/config")[0]
    assert should_exclude("__pycache__/x.pyc")[0]


def test_inspect_fixture_workspace():
    manifest = inspect_workspace(FIXTURE)
    paths = {entry.path for entry in manifest.files}
    assert "main.py" in paths
    assert "requirements.txt" in paths
    assert ".env" not in paths
    assert manifest.commands["test"] == ["python -m pytest"]
    assert any(dep.name == "pytest" for dep in manifest.dependencies)
    assert manifest.manifest_hash
