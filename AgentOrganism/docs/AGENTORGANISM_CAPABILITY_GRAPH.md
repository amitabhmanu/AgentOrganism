# AgentOrganism Capability Graph

## Purpose

The capability graph replaces direct goal-to-role hardcoding with an auditable reasoning layer.

Instead of:

```text
software-development -> product, developer, testing, security
```

AgentOrganism now resolves:

```text
goal/workflow -> capabilities -> roles -> differentiation requests
```

## MVP Shape

The MVP graph is deterministic and inspectable. It is not an LLM planner.

Example:

```text
Goal: Build a calculator
Workflow: software-development

Inferred capabilities:
  use_case_analysis
  python_implementation
  test_execution
  secret_pattern_scanning
  math_implementation

Resolved roles:
  product
  developer
  testing
  security
  math-developer
```

## Why This Matters

The stem agent can now explain why each specialist exists:

- `product` is needed for `use_case_analysis`
- `developer` is needed for `python_implementation`
- `testing` is needed for `test_execution`
- `security` is needed for `secret_pattern_scanning`
- `math-developer` is needed for `math_implementation`

This makes differentiation decisions reviewable and testable.

## Design Rules

- Goals infer capabilities.
- Capabilities map to one or more candidate roles.
- Required workflow capabilities can be declared by an organ.
- Keyword-derived capabilities can refine a specific task.
- Routing artifacts must include capability-to-role rationale.
- Missing roles become differentiation requests.

## Future Direction

The graph can later support:

- multiple candidate roles per capability
- confidence scores
- role substitution
- historical success weighting
- user approval thresholds
- LLM-assisted recommendations behind the same graph interface
