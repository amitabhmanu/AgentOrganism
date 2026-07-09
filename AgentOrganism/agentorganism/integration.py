from __future__ import annotations
from pathlib import Path
from .jsonio import write_json
from .paths import normalize_path, task_dir

def write_integration_summary(workspace: Path, task_id: str, task_request: str, outputs: list[dict], readiness: str):
    td=task_dir(workspace,task_id); lines=["# Integration Summary","",f"Task: `{task_id}`",f"Readiness: `{readiness}`","",f"Request: {task_request}",""]; warnings=[]
    for o in outputs:
        lines += [f"## {o['role'].title()} ({o['agent_id']})",""]
        for f in o.get("findings",[]): lines += [f"### {f['title']}",f["body"],f"Evidence: {', '.join(f.get('evidence', [])) or 'none'}",""]
        warnings += [f"{o['role']}: {w}" for w in o.get("warnings",[])]
        if o.get("limitations"): lines += ["Limitations:"]+[f"- {x}" for x in o["limitations"]]+[""]
    if warnings: lines += ["## Warnings"]+[f"- {w}" for w in warnings]+[""]
    summary=td/"integration-summary.md"; summary.write_text("\n".join(lines),encoding="utf-8")
    write_json(td/"evaluations"/"workflow.json", {"schema_version":"0.1","subject_id":task_id,"subject_type":"workflow","status":readiness,"warnings":warnings,"evidence":[normalize_path(summary)]})
    return summary
