# AgentOrganism Adaptive Memory

## Purpose

AgentOrganism records lightweight execution memory and uses it to influence future planning and routing.

The MVP memory loop is intentionally deterministic:

`execute workflow -> update memory -> annotate future plans -> score future routes`

## Stored Memory

Memory lives under `.agentorganism/memory/`:

- `performance.json` tracks assignments completed, failures, and warnings by agent.
- `capability-gaps.json` tracks missing capabilities and their last-seen task.
- `routing-history.json` records selected agents and missing capabilities for each route.

## Planning Behavior

When a new plan is written, remembered gaps for required capabilities are added to the plan evaluation criteria. This makes repeated missing capabilities visible before execution starts.

## Routing Behavior

When multiple agents can satisfy the same role, routing now considers:

- current load
- historical memory score
- stable agent ID tie-breaker

The memory score is:

`assignments_completed - (assignments_failed * 2.0) - (warnings_emitted * 0.25)`

This keeps routing explainable while allowing agents with better prior outcomes to be preferred.

## Limits

The current memory system does not retrain models, synthesize new role templates, or rewrite governance policy. It only surfaces experience as deterministic routing and planning signals.
