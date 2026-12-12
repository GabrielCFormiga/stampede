---
name: review-worktree
description: 'Prepare an isolated checkout of a specific PR revision for review, including multiple parallel reviews. Use for ''abre uma worktree para revisar''.'
---

# Prepare a review checkout

Resolve the repository, PR number, base and full head SHA from the host. Inspect `git worktree list --porcelain` and existing local branches. Reuse only an explicitly designated clean review tree at the same revision.

For a GitHub PR, after verifying the remote and substituting real values, fetch the PR ref without updating a local branch.

```sh
git fetch origin "refs/pull/$number/head"
git rev-parse FETCH_HEAD
git worktree add --detach "$destination" "$head"
git -C "$destination" rev-parse HEAD
git -C "$destination" status --short
```

Compare the fetched SHA to the requested head before adding the tree. Use the verified full SHA even if another fetch changes FETCH_HEAD. Choose a new sibling directory for each PR. Verify the base object is available too.

Keep credentials, private environment files and production connections out of review trees. Inspect changes to install scripts and hooks before running project code. If the project uses a worktree manager, verify its checkout and PR association instead of creating a duplicate.

Return path, base, head and the exact comparison to review. Launch a reviewer only when requested.
