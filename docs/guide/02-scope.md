# Decide what to build

Issue #42 says a student should be able to resume a timer. One person means refreshing a tab. Another means switching from a laptop to a phone. Both expect the same deadline, but only the second needs another device to see it.

## Check the old issue first

Use [evaluate-issue](../../skills/evaluate-issue/SKILL.md) to inspect the target branch. Ask for the revision and a verdict for the issue. Here are three possible outcomes for the refresh requirement.

| Evidence on main | Decision |
| --- | --- |
| A reload at 09:10 keeps the original 09:25 deadline, and the other requirements pass. | Already delivered. Keep the evidence and skip the patch. |
| The app saves the deadline but starts a new timer on reload. | Partial. Investigate the reload path. |
| The only passing run is on a PR branch and main is unavailable. | Insufficient evidence. Check main before claiming delivery. |

A closed issue or a field named `deadline` alone cannot tell you what the student sees.

## Define the new request

Use [shape-feature](../../skills/shape-feature/SKILL.md) when the expected behavior is still open.

```text
A student starts a session on a laptop and wants to finish it on
a phone. Walk through the existing flow. What is the smallest useful
change? Show what happens if the phone opens after the deadline.
Draft the first issue here.
```

One decision changes the design. Can the phone just display the remaining time, or can it pause the timer too? If both devices can write, the spec needs a rule for conflicting updates. Keep that decision separate from the reload fix.

## Split work only when it helps

For several dependent PRs, use [orchestrate-issue](../../skills/orchestrate-issue/SKILL.md).

```text
Map the PRs for restoring a timer on reload and opening it on
a second device. Identify shared files, dependencies and a check
for each PR. Stop at the plan.
```

Look for a concrete dependency. The phone needs a way to read the deadline from the account. A single-tab fix might already have everything it needs in local storage. If both changes edit the same timer store, sequence those edits.

[Previous chapter](01-setup.md) | [Guide](README.md) | [Reproduce and fix](03-build.md)
