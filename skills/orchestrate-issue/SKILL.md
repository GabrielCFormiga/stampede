---
name: orchestrate-issue
description: 'Plan or coordinate an epic across dependent PRs, worktrees and authorized workers. Use for requests like ''Coordinate this epic'' or to resume an interrupted delivery.'
---

# Coordinate an epic

Keep coordination in the current session. Read the epic, open PRs and current base. Build a small ledger in the conversation or the project's private task log. Keep one row per deliverable.

| Slice | Depends on | Base and head | Owner and checkout | Proof | Next event |
| --- | --- | --- | --- | --- | --- |
| Resume a session | Save deadline | PR 12 into main | Local tree A | Reload check pending | Base lands |

Draw edges for shared contracts, conflicting migrations and generated files. A single PR per independent user outcome is a good starting point. Keep overlapping writers sequential. When asked only for a plan, stop at the ledger.

For execution, give each active PR a distinct worktree. Delegate only within the authorized scope. Otherwise process ready rows yourself. Give each worker the accepted interface, allowed files, forbidden side effects, checks and return format. Reserve shared environments and ports before running tests.

In Orca, follow the bundled `orca-cli` and `orchestration` guides for supervised work. Find existing assignments by issue URL before dispatch. Keep the exact workspace address and worker identity in the private ledger. Use a child workspace for related tasks and `--no-parent` for independent work. Set the Git base separately for a stacked PR.

Check the launch receipt before starting anything else. A delivered prompt only proves delivery. If the response was lost, reconcile the existing operation before retrying. Use Orca mail for follow ups. For a one way transfer, report the recipient and delivery evidence and leave ownership there.

On each handoff, inspect the actual diff and proof. After a squash, compare the child patch to the new base and check that parent changes will not be replayed. Refresh head and CI before acting on a review. Never infer merge permission from approval.

Report a short update on material changes. On restart, rebuild state from Git and the tracker. If work is blocked, name the dependency and continue independent rows. Finish with integrated behavior, outstanding checks and ownership of cleanup.

For a cleanup handoff, reconcile each target from outside before reporting it removed. Use `close-worktree` when installed and closure was requested. Keep the handoff read only otherwise. Report who owns the next action even when the PR has merged.

| Checkout and head | Evidence preserved | Observed state | Owner and next action |
| --- | --- | --- | --- |
| Timer review at `7ab3210` | Review delivered | Retained, reporting session open | Reviewer exits and rechecks |
| Timer tests at `81cf004` | Verified export copy | Removed, absent from complete listing and disk | No action |
| Timer UI at `f21da09` | Published patch | Unconfirmed, response lost | Coordinator checks host before retry |
