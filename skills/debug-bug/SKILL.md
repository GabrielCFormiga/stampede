---
name: debug-bug
description: 'Reproduce and fix a reported defect, flaky check or production only regression. Use for requests like ''Find out why this breaks'' when the cause is unknown.'
---

# Isolate a bug

When a bug appears in only one Orca worktree, compare the checkout revision, setup outcome, ignored configuration names and server ownership before editing code. Use the bundled `orca-cli` guide to identify the workspace and its ports. Keep secret values out of logs.

Write the shortest failing sequence with input, expected result, observed result and environment. Preserve the first failure. For CI, distinguish echoed commands from actual error output and identify the earliest failed step on the affected revision.

Reproduce before editing. Match the user's build mode, data and navigation history. For a Next.js route that fails only on return, build and serve locally in production mode and follow A, B, back, forward. Opening B directly tests a different path.

Rank plausible explanations. Pick the cheapest observation that separates the top two. Trace a single value from producer to consumer and find the first divergence. Change one variable at a time. For intermittent failures, record attempts and failures with a bounded retry budget.

If asked to diagnose, report the evidence and stop. If asked to fix, turn the reproducer into a regression check, change the cause, rerun the original sequence and a neighboring success path. Remove temporary probes. If reproduction fails, report what was ruled out and the next discriminating measurement.
