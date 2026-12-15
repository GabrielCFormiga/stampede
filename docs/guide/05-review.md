# Review a PR

PR #87 claims to fix the timer reset. You want to check that a refresh keeps the original deadline and that an expired timer stays expired. Replace #87 with the full PR link.

## Review the right commit

If you need a separate checkout, start with [review-worktree](../../skills/review-worktree/SKILL.md).

```text
Prepare an isolated checkout for PR #87. Leave my current branch
alone. Show the base, PR head and checkout revision. Stop there.
```

The checkout revision should match the full PR head SHA. If you only need to read the diff, you can go straight to [review-pr](../../skills/review-pr/SKILL.md).

```text
Review PR #87 against issue #42. Try a refresh ten minutes into
a session and another just after expiry. Draft comments here.
Include the changed line and a way to reproduce each defect.
```

A useful finding tells the author how to see the failure. For example, if the app treats zero remaining seconds as a missing value, a reload exactly at 09:25 could restart the timer. Check whether a caller already handles expiry before raising that concern. Recheck the PR head before publishing any authorized comments.

## Check merge readiness

Ask "Can we merge PR #87?" for a read-only readiness check. Expect the current base and head, approvals, checks, conflicts and any missing evidence. If #87 has already merged and the latest changes are local, the answer should identify the missing PR. A readiness check leaves the branch and tracker alone.

## Respond as the author

Use [resolve-pr](../../skills/resolve-pr/SKILL.md) in the author's checkout when feedback arrives.

```text
Check the expiry comment against the latest head of PR #87.
If it still fails, fix it locally and run the regression check.
Draft a reply for each thread. Leave the threads open.
```

If a later commit already covers the case, cite the test and verified revision. If the fix exists only locally, say so in the draft.

## Keep track of what remains

A squash merge can leave two separate questions.

- **Can I retire this checkout?** Ask [close-worktree](../../skills/close-worktree/SKILL.md) to assess it. Compare the delivered patch with the recorded squash commit on the updated base. Check for local files, unsent drafts and active sessions. Ask for a verdict before removing anything.
- **Has anyone checked the deployed fix on a phone?** Use [update-obsidian](../../skills/update-obsidian/SKILL.md) if you track this in a vault. Keep one task linked to the PR until someone verifies the deployed build.

```text
Update the project note for PR #87. Record the merge and the
390 px browser check. Leave the real phone check open and link
the existing task instead of adding a second one.
```

## Mark a checkout in Orca

Ask "Can I remove this worktree?" for a read-only assessment. Run `/close-worktree` on its own or ask "Prepare this worktree for removal" to include a sidebar mark on a verified local secondary checkout. In Codex use `$close-worktree`.

| Example sidebar title | Meaning |
| --- | --- |
| 🗑️ Only after exit [PR 87] Timer reload | The reporting session must exit first. Recheck from outside. |
| 🗑️ Ready to remove [PR 87] Timer reload | The last inspection found no remaining blocker. |

The mark changes only the display name. It never expires automatically. Recheck before removal. To reuse the checkout, ask "Restore this worktree's original Orca title." The helper restores automatic branch naming or the original custom text. It stops if someone changed the title manually.

If Orca shows a listener named `codex`, run the check from the session that is finishing. Stampede can mark **Only after exit** when the only listener belongs to that exact foreground Codex process and all other checks pass. This requires a matching Orca terminal and a local `ps` that reports parent and foreground process groups. A matching working directory alone leaves ownership unverified.

Once the session exits, ask from another checkout, "Recheck the timer review worktree. Mark it ready only if every check passes. Leave it in place." Any listener or unavailable scan blocks **Ready to remove**. If Orca still reports conflicting terminal activity after bounded rechecks, the error names the fields and expected values. Check both the workspace summary and the terminal list before retrying.

The helper stores the original mode, title, applied mark and revision under `$XDG_STATE_HOME/stampede/marks` or `~/.local/state/stampede/marks`. Keep this private state on the same machine. If it is missing, restore the name manually. Orca does not lock the title during the operation, so avoid editing it concurrently.

[Previous chapter](04-verify.md) | [Guide](README.md) | [Research, data and contests](06-research.md)
