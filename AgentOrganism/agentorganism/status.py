from __future__ import annotations
from pathlib import Path
from .paths import organism_dir
from .registry import load_agents

def status_summary(workspace: Path):
    counts={s:0 for s in ["ready","busy","degraded","stale","failed","quarantined","retired"]}
    agents=load_agents(workspace)
    for a in agents: counts[a.health]=counts.get(a.health,0)+1
    active=0; td=organism_dir(workspace)/"tasks"
    if td.exists():
        for f in td.glob("*/task.json"):
            text=f.read_text(encoding="utf-8")
            if any(f'"status": "{s}"' in text for s in ["submitted","planned","routing","running","evaluating","integrating"]): active+=1
    return {"agents":counts,"active_tasks":active,"total_agents":len(agents)}
