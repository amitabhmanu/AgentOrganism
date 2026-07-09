import subprocess, sys

def run_cli(tmp_path,*args): return subprocess.run([sys.executable,"-m","agentorganism","--workspace",str(tmp_path),*args],capture_output=True,text=True)

def test_cli_help():
    r=subprocess.run([sys.executable,"-m","agentorganism","--help"],capture_output=True,text=True)
    assert r.returncode==0 and "agentorganism" in r.stdout

def test_cli_init_status_and_task(tmp_path):
    assert run_cli(tmp_path,"init","--force").returncode==0
    r=run_cli(tmp_path,"status"); assert r.returncode==0 and "Agents:" in r.stdout
    r=run_cli(tmp_path,"task","submit","Run quality review"); assert r.returncode==0 and "Submitted" in r.stdout

def test_cli_runtime_configuration(tmp_path):
    assert run_cli(tmp_path,"init","--force").returncode==0
    executable=tmp_path/"codex-test.exe"
    r=run_cli(tmp_path,"runtime","set","deterministic","--executable",str(executable))
    assert r.returncode==0 and "Backend: deterministic" in r.stdout
    assert str(executable) in r.stdout
