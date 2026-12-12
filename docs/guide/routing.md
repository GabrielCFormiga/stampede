# How `/stampede` picks a skill

Give the agent a goal and a way to tell when it is done. The [stampede skill](../../skills/stampede/SKILL.md) gives your agent a table of decisions. The agent reads your request, matches the next decision to a row and opens that skill's instructions. You can use your own language. There is no separate routing service.

## One issue, three different requests

| Try this in Claude Code | First skill | Where it stops |
| --- | --- | --- |
| `/stampede Did PR #87 fix issue #42 on main?` | [evaluate-issue](../../skills/evaluate-issue/SKILL.md) | A verdict and evidence from the target branch |
| `/stampede Review PR #87 for regressions in the timer.` | [review-pr](../../skills/review-pr/SKILL.md) | Draft findings for the reviewed revision |
| `/stampede Fix the timer reset reported in the review of PR #87.` | [resolve-pr](../../skills/resolve-pr/SKILL.md) | A verified local fix or an explanation, with a draft reply |

In Codex, use `$stampede` with the same text. All three requests mention the same PR. The difference is whether you want to check delivery, find problems or address feedback. Even if you omit "on main" in the first question, a fix that exists only on the PR branch is still pending on the target branch.

## When a request needs more than one skill

```text
/stampede Check issue #42 on main. Only if the timer still resets,
fix it locally and show the regression test. Leave the PR untouched.
```

The first decision is whether the bug still exists. The result determines whether any code should change.

```mermaid
flowchart TD
    A["/stampede"] --> B["evaluate-issue<br/>Check the timer on main"]
    B --> C{"Does the timer reset?"}
    C -->|No| D["Report the existing fix"]
    C -->|Unknown| E["Report the missing evidence"]
    C -->|Yes| F{"Is the cause known<br/>and the fix scoped?"}
    F -->|Yes| G["implement-issue<br/>Make the failing check pass"]
    F -->|No| H["debug-bug<br/>Isolate the cause and fix it"]
    G --> I["Report the local diff and checks"]
    H --> I
```

For a timer started at 09:00, a reload at 09:10 should leave 15 minutes on a 25-minute session. If the deadline stays at 09:25, the agent can report that evidence and stop. If the agent cannot check main, it cannot conclude that the timer resets.

Remove the instruction to fix the bug and the agent stops after the verdict, even if it reproduces the reset. Add a request for a browser check and [qa-flow](../../skills/qa-flow/SKILL.md) can verify the result on the requested build.

## Steer the choice

- **Preview a route.** Ask `/stampede Which skill would you use to compare these models? Explain only.` Expect [run-experiment](../../skills/run-experiment/SKILL.md) and a reason. No benchmark runs.
- **Clear up ambiguity.** If you ask to "handle PR #87" and context leaves the action unclear, expect a question about reviewing the diff or addressing feedback.
- **Choose directly.** Name a specialist when you already know which one to use. The [catalog](../../README.md#skills) has an example for each.
- **Check availability.** With a [partial install](01-setup.md#install-a-subset), the agent may need a missing skill file. If no workflow fits, it can handle the task directly and tell you that it did so.

[Set up stampede](01-setup.md) | [Guide](README.md) | [Decide what to build](02-scope.md)
