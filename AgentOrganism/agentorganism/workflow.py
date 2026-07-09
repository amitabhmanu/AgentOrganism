from __future__ import annotations
from pathlib import Path
from .assignments import create_assignment, execute_assignment
from .differentiation import differentiate
from .evaluation import evaluate_assignment, workflow_readiness
from .integration import write_integration_summary
from .jsonio import read_json, write_json
from .memory import update_memory
from .mitosis_adapter import RealMitosisAdapter
from .paths import normalize_path, task_dir
from .registry import load_agents, update_agent
from .recovery import recover_assignment
from .routing import route
from .specialization import decide_request, submit_request, update_request
from .tasks import load_plan, load_task, save_task, write_plan
from .timeutil import utc_now

def run_task(workspace: Path, task_id: str, adapter=None, allow_differentiate=True):
    workspace=workspace.resolve(); task=load_task(workspace,task_id); plan=load_plan(workspace,task_id) if (task_dir(workspace,task_id)/"plan.json").exists() else write_plan(workspace,task_id)
    task.status="routing"; save_task(workspace,task); adapter=adapter or RealMitosisAdapter(workspace)
    decision=route(workspace,task_id,plan.required_capabilities,utc_now(),plan.required_roles)
    if decision.differentiation_requests and allow_differentiate:
        for req in decision.differentiation_requests:
            try: differentiate(workspace,adapter,req["role"],source=workspace)
            except Exception as exc: decision.rationale.append(f"Differentiation failed for {req['role']}: {exc}")
        decision=route(workspace,task_id,plan.required_capabilities,utc_now(),plan.required_roles)
    td=task_dir(workspace,task_id); write_json(td/"routing.json",decision.to_dict()); task.routing_path=normalize_path(td/"routing.json")
    if decision.missing_capabilities: task.status="blocked"; save_task(workspace,task); raise RuntimeError(f"Missing capabilities: {', '.join(decision.missing_capabilities)}")
    agents={a.agent_id:a for a in load_agents(workspace)}; task.status="running"; save_task(workspace,task); target=Path(task.workspace).resolve(); outputs=[]; evals=[]
    if plan.workflow_type=="software-development":
        target=td/"developed_app_workspace"
        target.mkdir(parents=True,exist_ok=True)
    queue=list(decision.selected_agents)
    index=0
    while index < len(queue):
        agent_id=queue[index]
        index += 1
        agents={a.agent_id:a for a in load_agents(workspace)}
        agent=agents[agent_id]; agent.health="busy"; agent.load=1.0; agent.updated_at=utc_now(); update_agent(workspace,agent)
        assignment=create_assignment(workspace,task_id,agent.agent_id,agent.role,target); assignment.instructions=task.user_request
        output=execute_assignment(workspace,assignment,target); outputs.append(output)
        if plan.workflow_type=="software-development" and agent.role in {"developer","math-developer"}:
            dev_app=Path(assignment.output_dir)/"developed_app"
            if dev_app.exists(): target=dev_app
        for req in output.get("specialization_requests",[]):
            requested_role=req.get("requested_role")
            if requested_role and allow_differentiate:
                existing=next((a for a in load_agents(workspace) if a.role==requested_role and a.health in {"ready","degraded"}), None)
                if existing is None:
                    request=submit_request(workspace,task_id,agent.agent_id,requested_role,req.get("reason",""),req.get("capabilities_needed",[]))
                    request=decide_request(workspace,request["request_id"])
                    if request["status"]=="approved":
                        update_request(workspace,request["request_id"],"creating")
                        try:
                            existing=differentiate(workspace,adapter,requested_role,source=workspace,parent_agent_id=agent.agent_id,generation=agent.generation+1)
                            update_request(workspace,request["request_id"],"created",existing.agent_id)
                        except Exception as exc:
                            update_request(workspace,request["request_id"],"failed",reason=str(exc))
                            output.setdefault("warnings",[]).append(f"Specialization failed for {requested_role}: {exc}")
                    else:
                        output.setdefault("warnings",[]).append(f"Specialization rejected for {requested_role}: {', '.join(request['decision_reasons'])}")
                if existing is not None and existing.agent_id not in queue:
                    queue.insert(index, existing.agent_id)
        task.status="evaluating"; save_task(workspace,task)
        evaluation=evaluate_assignment(workspace,task_id,assignment.assignment_id,output,plan.workflow_type)
        output,evaluation,recovery_attempts=recover_assignment(
            workspace,task_id,assignment,output,evaluation,plan.workflow_type
        )
        if recovery_attempts:
            output.setdefault("findings",[]).append({
                "severity":"info" if evaluation["status"]!="failed" else "warning",
                "title":"Recovery attempted",
                "body":f"{len(recovery_attempts)} governed repair attempt(s); final status {evaluation['status']}.",
                "evidence":[attempt["evaluation_path"] for attempt in recovery_attempts],
            })
        output["evaluation_status"]=evaluation["status"]
        output["evaluation_warnings"]=evaluation.get("warnings",[])
        for warning in evaluation.get("warnings",[]):
            if warning not in output.setdefault("warnings",[]):
                output["warnings"].append(warning)
        evals.append(evaluation)
        agent.health="degraded" if output.get("warnings") else "ready"; agent.load=0.0
        if output.get("warnings") and agent.role=="testing": agent.failure_count+=1
        if agent.failure_count>=2: agent.health="quarantined"
        agent.updated_at=utc_now(); update_agent(workspace,agent)
    task.status="integrating"; save_task(workspace,task); readiness=workflow_readiness(evals); summary=write_integration_summary(workspace,task_id,task.user_request,outputs,readiness)
    update_memory(workspace,outputs,read_json(td/"routing.json"),evals); task.status="completed" if readiness!="failed" else "failed"; task.readiness=readiness; task.summary_path=normalize_path(summary); save_task(workspace,task); return str(summary)
