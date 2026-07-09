import sys

import pytest

from agentorganism.errors import GovernanceError
from agentorganism.execution import command_key, ensure_command_allowed, run_governed_command
from agentorganism.init import initialize

def test_command_key_normalizes_current_python():
    assert command_key([sys.executable,"-m","pytest","-q"])=="python -m pytest"

def test_governed_runner_allows_pytest_inside_workspace(tmp_path):
    initialize(tmp_path,force=True)
    app=tmp_path/"app"
    app.mkdir()
    (app/"test_sample.py").write_text("def test_ok():\n    assert True\n",encoding="utf-8")
    result=run_governed_command(tmp_path,[sys.executable,"-m","pytest","-q"],app)
    assert result["status"]=="passed"
    assert result["command_key"]=="python -m pytest"
    assert result["cwd"].endswith("/app")

def test_execution_rejects_shell_and_unknown_commands(tmp_path):
    initialize(tmp_path,force=True)
    with pytest.raises(GovernanceError,match="Shell execution"):
        ensure_command_allowed(tmp_path,[sys.executable,"-m","pytest"],tmp_path,shell=True)
    with pytest.raises(GovernanceError,match="not allowed"):
        ensure_command_allowed(tmp_path,[sys.executable,"-c","print('no')"],tmp_path)

def test_execution_rejects_cwd_outside_workspace(tmp_path):
    initialize(tmp_path/"organism",force=True)
    outside=tmp_path/"outside"
    outside.mkdir()
    with pytest.raises(GovernanceError,match="outside allowed execution roots"):
        ensure_command_allowed(tmp_path/"organism",[sys.executable,"-m","pytest"],outside)
