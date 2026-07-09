# AgentOrganism Recursive Differentiation

## Purpose

AgentOrganism supports controlled recursive differentiation: a specialized agent can identify that a task exceeds its current capability and request a more specialized clone.

The specialist does not directly create the clone. It emits a specialization request. The stem agent and governance layer approve the request, AgentMitosis creates and evaluates the clone, and AgentOrganism registers the clone only if readiness policy passes.

## Core Rule

```text
specialized agent may request differentiation
stem agent authorizes differentiation
AgentMitosis performs clone creation and evaluation
AgentOrganism registers ready clones and resumes routing
```

This avoids uncontrolled recursive cloning while allowing the organism to become more capable during a workflow.

## Example

For a software-development task:

```text
stem-agent
  -> product-agent
  -> developer-agent
      detects calculator/math-specific implementation need
      requests math-developer-agent
  -> math-developer-agent
      implements calculator code
  -> testing-agent
      runs generated tests
  -> security-agent
      reviews generated artifact
```

## Specialization Request Shape

```json
{
  "requesting_agent_id": "developer-agent-01",
  "requesting_role": "developer",
  "requested_role": "math-developer",
  "reason": "Calculator use case requires arithmetic operation implementation.",
  "capabilities_needed": ["math_implementation", "python_implementation"]
}
```

## Governance

Default MVP policy:

- stem agent remains the only entity that executes differentiation
- specialized agents may request approved super-specialists
- requests are denied if the role is unknown
- requests are denied if readiness evaluation fails
- recursive depth remains bounded by generation policy

## MVP Super-Specialist Roles

- `math-developer`: implements small arithmetic Python use cases.
- `api-developer`: scaffolded role for future simple API use cases.
- `unit-test-specialist`: scaffolded role for deeper test generation and review.

## Acceptance Criteria

- A specialist can emit a specialization request in an assignment output.
- The workflow captures that request as evidence.
- The stem differentiates the requested super-specialist through AgentMitosis.
- The registered super-specialist performs the focused assignment.
- The final workflow report includes both the requesting specialist and the super-specialist.
- Tests prove that a calculator use case is implemented by `math-developer`, not the generic `developer`.
