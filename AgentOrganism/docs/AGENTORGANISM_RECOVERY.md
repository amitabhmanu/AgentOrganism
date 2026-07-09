# AgentOrganism Recovery And Retry

Software-development assignments now have a bounded recovery phase:

```text
evaluate -> diagnose -> repair -> re-evaluate -> recover or exhaust budget
```

Recovery is controlled by `governance.json`. It is enabled only for configured
workflow types and producer roles, and it stops at `max_repair_attempts`.

The repair implementation reruns the producer's bounded work loop. It may write
only inside the current task directory. Commands still pass through the central
execution policy.

Evidence is retained under:

```text
.agentorganism/tasks/<task-id>/recovery/<assignment-id>/
```

The initial failed evaluation is preserved, each attempt has its own record and
evaluation, and the canonical assignment evaluation contains the final result.

This MVP recovery mechanism repairs supported deterministic templates. It does
not yet perform open-ended source diagnosis or autonomous patch synthesis.
