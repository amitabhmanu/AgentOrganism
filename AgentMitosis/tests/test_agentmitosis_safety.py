import pytest
from agentmitosis.safety import SafetyError, validate_clone_name, validate_clone_output


def test_validate_clone_name_accepts_simple_name():
    assert validate_clone_name("child-agent") == "child-agent"


def test_validate_clone_name_rejects_path_like_name():
    with pytest.raises(SafetyError):
        validate_clone_name("../bad")


def test_validate_clone_output_rejects_source(tmp_path):
    with pytest.raises(SafetyError):
        validate_clone_output(tmp_path, tmp_path)


def test_validate_clone_output_accepts_sibling(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    output = tmp_path / "child"
    assert validate_clone_output(source, output) == output.resolve()
