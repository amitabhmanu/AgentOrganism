from agentorganism.jsonio import read_json, write_json

def test_write_json_round_trip(tmp_path):
    p=tmp_path/"nested"/"data.json"; write_json(p,{"b":1,"a":2})
    assert read_json(p)=={"a":2,"b":1}
    assert p.read_text(encoding="utf-8").endswith("\n")
