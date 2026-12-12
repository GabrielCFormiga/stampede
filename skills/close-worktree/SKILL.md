---
name: close-worktree
description: 'Check whether a worktree can be retired safely after a PR or review. Use for ''posso apagar?'', cleanup or a worktree handoff.'
---

# Retire a worktree safely

Identify the exact path, branch and upstream. Check all linked worktrees and inspect the target from inside it.

```sh
git worktree list --porcelain
git status --short --branch --untracked-files=all
git status --short --ignored=matching
git diff --stat
git diff --cached --stat
git stash list
```

Look for ignored local outputs, unsent review drafts, running tasks and files that exist only here. Check filenames without exposing their contents. Stashes are shared across worktrees. Do not drop them.

For implementation, verify the published PR head matches the local tip and the merge is reachable on the updated base. With a squash, verify the host's recorded merge SHA and compare the delivered patch. A failed ancestry test on the feature tip alone is inconclusive. For a review tree, verify the requested review was delivered or saved.

Report safe, blocked or unverified with the exact reason and any remaining QA. Stop on unique work or a stale remote. A local commit may survive in a branch after removal, but ignored files disappear with the directory. Verify a separate recovery copy and repeat the checks before changing the verdict. When authorized to prepare closure, stop only owned processes and detach a clean tree if needed. Leave removal to the user unless explicitly requested. Never force deletion or prune unrelated branches.
