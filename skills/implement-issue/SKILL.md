---
name: implement-issue
description: 'Implement a scoped issue or feature with tests, from the first failing behavior to a reviewable diff. Use for requests like ''Pick up this issue'' or ''Implement #42''.'
---

# Implement an issue

In Orca, use the bundled `orca-cli` guide. Compare `orca worktree current --json` and `orca reference find "$issue_url" --json` with the requested project and Git branch. Reuse the assigned checkout. If a new workspace is needed, use Orca's worktree creation with the full issue URL as `--reference`. Check the base and setup result before editing. A fresh checkout may lack local skills and ignored configuration. Never copy secrets from a sibling tree.

Read the target project's rules, status, base and linked decisions. Locate the nearest shipped example, including its tests. Reconcile stale acceptance criteria with current behavior. Preserve unrelated edits and work in the requested checkout.

1. Pick the thinnest useful path. State the input, public output and a check that would fail if the change were absent.
2. Exercise that path through a public interface. Run the test first and confirm why it fails. If automation is impractical, capture a repeatable manual baseline.
3. Make the smallest change that passes. Run it again. Repeat for each missing behavior, including the failure case with the highest cost. Mock external boundaries sparingly.
4. Simplify while green. Keep details behind the existing interface and remove only dead code introduced here. Update the spec or decision record when the project expects one.
5. Review the complete diff against the requirements. Run focused checks during edits and the project's full required checks on the finished tree. Report what actually ran.

If asked for a PR, check the staged patch and commit identity, run required reviews on the exact revision, then verify the remote head after push. Link the issue and pair each claim with evidence. Omit model signatures and attribution trailers. Leave merging and deployment separate.
