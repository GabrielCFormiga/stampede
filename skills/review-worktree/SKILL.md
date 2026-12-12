---
name: review-worktree
description: 'Prepare an isolated checkout of a specific PR revision for review, including multiple parallel reviews. Use for requests like ''Set up a separate worktree to review this PR''.'
---

# Prepare a review checkout

Resolve the repository, PR number, base and full head SHA from the host. Inspect `git worktree list --porcelain` and existing local branches. Reuse only an explicitly designated clean review tree at the same revision.

For a GitHub PR, verify the remote and fetch the PR ref without updating a local branch. Compare the fetched SHA with the requested head before creating anything. Verify the base object is available too.

```sh
git fetch origin "refs/pull/$number/head"
git rev-parse FETCH_HEAD
```

## In Orca

Use the bundled `orca-cli` guide to resolve the executable and host. These commands assume a local managed project. Search by full PR URL first. Inspect existing matches before deciding to create a workspace.

```sh
orca reference find "$pr_url" --json
```

For a new independent review, use a unique name and the verified full head SHA as the starting ref. Skip setup until the PR's scripts have been inspected.

```sh
orca worktree create --name "review-$number" --no-parent --base-branch "$head" --reference "$pr_url" --setup skip --json
```

Read the returned workspace ID and path. Confirm the PR link and compare `git -C "$destination" rev-parse HEAD` to the pinned SHA. Check the working tree is clean. A reference identifies the PR but does not select its revision. If creation fails or the SHA differs, inspect the workspace before retrying. Never create a second tree behind Orca's back.

## Outside a worktree manager

Choose a new sibling directory for each PR. Use the verified full SHA even if another fetch changes FETCH_HEAD.

```sh
git worktree add --detach "$destination" "$head"
git -C "$destination" rev-parse HEAD
git -C "$destination" status --short
```

## Before handing off

Keep credentials, private environment files and production connections out of review trees. Inspect changes to install scripts and hooks before running project code. Recheck the PR head and report if it moved.

Return path, base, head and the exact comparison to review. Launch a reviewer only when requested.
