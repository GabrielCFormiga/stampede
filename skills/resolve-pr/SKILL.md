---
name: resolve-pr
description: 'Address review comments on an existing PR, verify fixes and draft thread replies. Use for requests like ''Address the review feedback'' or ''Fix the issues raised on this PR''.'
---

# Address review feedback

In Orca, use the bundled `orca-cli` guide and `orca reference find "$pr_url" --json` to locate the author's workspace. A reviewer may have a separate checkout at the same SHA. Verify the push branch and check for another active writer before editing. Preserve unpublished commits.

Confirm the PR head matches the working branch. Read review summaries, inline threads including outdated ones, and current checks. Map each request to the current code. Group duplicates while preserving their thread links.

For each request decide whether to fix, show existing coverage, explain disagreement or ask for an unresolved product decision. Reproduce the concern first. A stale line can still describe a live bug. Never change behavior merely to agree with a reviewer.

Make focused fixes and run the smallest regression check per group, followed by the project checks. Compare the new patch against both the reviewed head and the target base. Verify no unrelated changes slipped in.

Draft one answer per thread in the reviewer's language. Cite a real published revision only after verifying it on the remote. Otherwise say the fix is local. For disagreement, show the counterexample and confirm wording with the user before posting.

Keep pushes, replies and review requests within the permission given. Leave thread resolution to the reviewer unless specifically asked. Report open questions separately from completed fixes.
