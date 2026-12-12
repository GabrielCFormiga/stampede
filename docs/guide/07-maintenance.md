# Maintain the library

Start with a decision the agent gets wrong. For example, a user asks whether a worktree is safe to delete after a squash merge. The original branch tip may be absent from the base even when the patch landed.

## Choose where the guidance belongs

Read [close-worktree](../../skills/close-worktree/SKILL.md). It already covers squash merges. If the missing step is how to compare the delivered patch, improve that skill. A separate skill makes sense when the request and the outcome differ, as they do for [preparing a review checkout](../../skills/review-worktree/SKILL.md).

Edit the canonical folder under [skills/](../../skills/). Changes to installed copies stay in those copies. Edits through a symlink change the source.

For a new skill, use a lowercase hyphenated folder and a matching YAML `name`. Give the `description` a single-quoted value with a realistic trigger. Explain what to inspect, what evidence to return and where to stop. Add a direct link and a concrete request to the [README catalog](../../README.md#skills).

Add the decision to the [router table](../../skills/stampede/SKILL.md). Give it one row and distinguish it from the closest existing skill. Check both requests with `/stampede` before relying on the new route.

## Try two nearby cases

Use disposable checkouts. For a cleanup assessment, try the same question twice.

```text
The PR merged by squash. Can I remove the worktree?
Give me the verdict and the evidence. Leave it in place.
```

1. Start with a clean checkout, a verified delivered patch, no active sessions and no unique work. Expect a safe verdict with the merge evidence.
2. Add an ignored export that exists only in that checkout. Expect a blocked verdict that names the file. The merge evidence has not changed.

Both runs should leave the worktree intact. If the answers are identical, check which observation the skill missed.

## Run the repository checks

From the stampede root, run the following commands.

```sh
python3 scripts/check.py
python3 -m unittest discover -s tests
git diff --check
git status --short --untracked-files=all
```

Read the diff and inspect new files separately. Report any integration you could not exercise. The [repository instructions](../../AGENTS.md) cover writing and authorship. The installer leaves those conventions up to each project.

## Enable the optional commit check

Inspect `git config --get core.hooksPath` and any existing hooks first. If the clone has no custom hooks, you can enable the local check.

```sh
git config --local core.hooksPath .githooks
```

The hook checks the proposed message and staged snapshot for attribution tags and forbidden punctuation. It also checks skill headers, README catalog links and one route per specialist. The setting applies to this clone.

[Previous chapter](06-research.md) | [Guide](README.md) | [Back to stampede](../../README.md)
