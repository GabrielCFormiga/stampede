---
name: shape-feature
description: 'Turn a rough product idea or disputed requirement into a small testable spec and independent issues. Use for scoping, design interviews or requests like ''Design the user flow''.'
---

# Shape a feature

Find the person with the problem and one recent example of what they did instead. Inspect the closest existing flow. Distinguish observed friction from a proposed solution. Check whether a smaller change already solves it.

For a costly fork, sketch two different interfaces using the same concrete example. Trace where state lives, who can change it, and what happens on retry. Recommend one with its tradeoff. Resolve technical questions in the repo. Ask one consequential product question at a time only when its answer would change the plan.

Draft a short spec in the project vocabulary.

- Describe the starting state, action, visible result and failure path.
- Give one example with real field names and synthetic values. Name the invariant that survives reload or concurrent use.
- List exclusions and how to measure success.
- Slice the first issue so one actor can complete one path. Include a check for each slice and only genuine dependency edges.

For example, deliver saving and reopening one card before bulk import. Splitting storage, API and UI into separate issues would delay the first usable result. Draft locally unless publication was requested.
