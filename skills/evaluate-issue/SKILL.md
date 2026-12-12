---
name: evaluate-issue
description: 'Check whether an issue is still worth doing against the current base. Use for backlog triage or questions like ''essa issue ainda faz sentido?''. Read only.'
---

# Evaluate an issue

Read the issue, later decisions, linked changes and the target branch. Record the revision. A fix on a feature branch is still pending on the base. If the base is stale, qualify the verdict.

Rewrite each requirement as an observable outcome for a specific actor. Look for the entry point, the code that enforces it and a test or actual run. Search renamed concepts and closed PRs before treating a missing symbol as missing behavior.

| Outcome | Evidence on base | Gap | Smallest decisive check |
| --- | --- | --- | --- |
| A student can resume a timer | Storage saves the deadline | Reload path never reads it | Reload after ten seconds and compare remaining time |

Give one verdict per issue. Use ready, partial, blocked, already delivered, obsolete or insufficient evidence. An obsolete issue needs evidence that the requirement changed. A closed ticket alone proves neither delivery nor obsolescence.

Recommend the next useful change and what to exclude. For a backlog, put unblocking work first. Leave the tracker untouched.
