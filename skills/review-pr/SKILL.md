---
name: review-pr
description: 'Review a PR or local diff for actionable regressions and missing requirements. Use for ''revisa o PR'' or a second opinion before push. Default to a read only draft.'
---

# Review a change

For an Orca review, follow the bundled `orca-cli` guide. Compare the current workspace's references and local HEAD with the requested PR. If they differ, inspect the pinned diff directly or use a dedicated review checkout. Never switch the author's active branch to perform a review.

Pin the base and head. Compare from the merge base. For local edits include staged, unstaged and relevant new files. Read the issue, spec, previous discussions and check results for this head.

First trace one user action through the changed code. Then try to break the proposed behavior with a concrete input. Consider different roles, interrupted writes, stale clients, repeated requests and old data only where relevant. Check callers and tests outside the diff for guards that disprove a finding.

Separate correctness from maintenance. For each surviving issue, anchor one comment to a changed line, give the trigger and consequence, and suggest a minimal fix or regression test. Drop speculative concerns and personal style preferences.

- 🔴 Bloqueante means a demonstrated defect, broken requirement or failed required check.
- 🟡 Sugestão means a useful improvement that can ship later.
- 🔵 Nit means a small optional detail supported by local convention.

Draft in Brazilian Portuguese unless the project requires another language. Skip praise and plot summaries. Example:

> 🔴 Bloqueante `timer.ts:42` Ao recarregar a página, o timer volta a 25 minutos. Salve o prazo absoluto e teste a retomada após um minuto.

If clean, state the scope and untested paths. Recheck the head before sending anything. Publish only when authorized, without attribution footers. Reviewing never implies merging.
