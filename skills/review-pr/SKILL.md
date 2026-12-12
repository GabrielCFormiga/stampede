---
name: review-pr
description: 'Review a PR or local diff for actionable regressions and missing requirements. Use for requests like ''Review this PR'' or a second opinion before a push. Default to a read-only draft.'
---

# Review a change

For an Orca review, follow the bundled `orca-cli` guide. Compare the current workspace's references and local HEAD with the requested PR. If they differ, inspect the pinned diff directly or use a dedicated review checkout. Never switch the author's active branch to perform a review.

Pin the base and head. Compare from the merge base. For local edits include staged, unstaged and relevant new files. Read the issue, spec, previous discussions and check results for this head.

First trace one user action through the changed code. Then try to break the proposed behavior with a concrete input. Consider different roles, interrupted writes, stale clients, repeated requests and old data only where relevant. Check callers and tests outside the diff for guards that disprove a finding.

Separate correctness from maintenance. For each surviving issue, anchor one comment to a changed line, give the trigger and consequence, and suggest a minimal fix or regression test. Drop speculative concerns and personal style preferences.

- 🔴 Blocker means a demonstrated defect, broken requirement or failed required check.
- 🟡 Suggestion means a useful improvement that can ship later.
- 🔵 Nit means a small optional detail supported by local convention.

Draft comments and severity labels in the language of the request unless the project requires another language. Skip praise and plot summaries.

> 🔴 Blocker `timer.ts:42` Reloading the page resets the timer to 25 minutes. Save the original deadline and test that a reload after one minute leaves 24 minutes on the clock.

If clean, state the scope and untested paths. Recheck the head before sending anything. Publish only when authorized, without attribution footers. Reviewing never implies merging.
