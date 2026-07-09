# AgentOrganism Specialization Governance

## Purpose

Recursive differentiation is governed as an auditable lifecycle rather than a direct clone call:

`request -> policy decision -> create -> evaluate -> register`

## Policy

- Only the stem owns clone creation authority.
- Specialized agents may request only child roles listed in the delegation policy.
- Requests carry the requesting agent, parent role, requested role, task, rationale, capabilities, and proposed generation.
- Generation, organism-size, and per-task specialization budgets are checked before creation.
- AgentMitosis evaluation remains mandatory before registration.
- Rejected and failed requests remain in the specialization request store.

## Default Delegation

- `developer` may request `math-developer`, `api-developer`, or `unit-test-specialist`.
- `math-developer` may request `unit-test-specialist`.
- `testing` may request `unit-test-specialist`.

The default maximum generation is two, so a generation-two agent's request is recorded and rejected before cloning.

## Evidence

The request ledger is stored at:

`.agentorganism/registry/specialization-requests.json`

Created children record their actual requesting parent and generation in both the AgentOrganism registry and AgentMitosis lineage reference.
