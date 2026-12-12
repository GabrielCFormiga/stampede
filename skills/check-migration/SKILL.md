---
name: check-migration
description: 'Review or test database migrations across worktrees, staging and release. Use for Supabase schema drift, version collisions and rollout order.'
---

# Check a migration

Compare filenames and versions on the branch, updated base and authorized environment history. Confirm the target by a nonsecret project identifier. A worktree can share a database with another branch. Prefer disposable databases for replay.

Build a small table of version, local file, base file, applied state and content evidence. Mark unknown when the remote records only a version. Two files with the same prefix can cause a runner to skip different SQL silently.

- For a collision between unapplied files, choose a free ordered version on the incoming branch and check dependent references.
- Treat a version on the release branch or in production as immutable. Compare actual schema and data effects and plan a forward correction for each affected environment.
- If an unmerged PR ran only on staging, inspect actual objects and grants there before predicting which SQL ran. Keep the base version and renumber the incoming file in source. Separately plan reconciliation for the affected staging instance. Test that plan on a copy. A fresh replay must still work without staging specific patches.
- If the local history belongs to another branch, reproduce on a clean instance before blaming this PR. Never repair shared history to make a local test pass.

Test both clean replay and upgrade from the previous schema with representative rows. Check nulls, defaults, permissions, row visibility and compatibility with the old client during rollout. Run the project's database test harness so helper extensions and roles match CI.

Report evidence per environment, remaining lock or backfill risks and recovery steps. Shared writes require explicit scope.
