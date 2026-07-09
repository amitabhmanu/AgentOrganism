from agentmitosis.lineage import empty_store, render_lineage, upsert_lineage
from agentmitosis.models import LineageEntry


def test_render_empty_lineage():
    assert render_lineage(empty_store()) == "No lineage entries found."


def test_upsert_and_render_lineage(tmp_path):
    entry = LineageEntry("child", ".", "agents/child", "p", "c", "now", "now", "completed", [], "ready")
    store = upsert_lineage(tmp_path / "lineage.json", entry)
    text = render_lineage(store)
    assert "child" in text
    assert "ready" in text
