# Stampede v1.1.0 (unreleased)

## Find finished worktrees in Orca

Run [close-worktree](../../skills/close-worktree/SKILL.md) to prepare a local secondary checkout for removal. A verified checkout gets one English prefix on its display name. The original title stays visible after the prefix.

| Prefix | When it appears |
| --- | --- |
| 🗑️ Only after exit | Only the reporting session still needs to exit |
| 🗑️ Ready to remove | A check from outside found no remaining blocker |

A safety question alone leaves the title untouched. Neither mark removes a worktree. Recheck before deleting or reusing it. See [how to restore the title](../guide/05-review.md#mark-a-checkout-in-orca).

## Check installed skills

From the source checkout, compare the skills in both agent directories with this version.

```sh
python3 scripts/install.py ../my-project --diagnose
```

[Installation diagnostics](../guide/01-setup.md#check-an-installation) help identify local overrides and copies that need an update. Copy the whole skill directory when upgrading a standalone installation. The sidebar helper ships inside the skill.

## Review and hand off work

- Ask [review-pr](../../skills/review-pr/SKILL.md) "Can we merge PR #87?" for a verdict tied to the current revisions. A new local change needs its own evidence.
- Ask [stampede](../../skills/stampede/SKILL.md) "Check #42 and mark verified items" to separate the [read-only assessment](../../skills/evaluate-issue/SKILL.md) from confirmed tracker edits.
- Ask [orchestrate-issue](../../skills/orchestrate-issue/SKILL.md) to hand off an epic with the observed state, preserved evidence and next owner for each checkout.
