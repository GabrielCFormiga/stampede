---
name: close-worktree
description: 'Assess worktrees after a PR or review, prepare them for removal, or restore an Orca sidebar title. Use for cleanup, handoffs or questions like ''Can I delete this worktree?'''
---

# Retire a worktree safely

Decide the scope before acting. A safety question, preview or read-only request leaves everything untouched. A bare invocation, "Run close-worktree on this worktree" or a request to prepare closure includes marking eligible Orca worktrees. Respect any narrower instruction. Marking never includes removal. For a restore-only request, verify the target and use `clear` below without preparing closure.

In Orca, follow the bundled `orca-cli` guide. Match the exact workspace address and host in `orca worktree ps --json`. Check attached sessions, child tasks, terminals and ports. A clean checkout can still have a running agent. If ownership or session state is unclear, report it as unverified.

For a cleanup assessment, use `orca workspace cleanup preview --json` only as supporting evidence. Never run a workspace wide cleanup for a single target. Prefer Sleep when sessions should resume. For an explicitly requested removal, use Orca with the verified selector from outside the target. Do not detach or remove a managed checkout with raw Git.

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

Report safe, blocked or unverified with the exact reason and any remaining QA. Unique work blocks closure. A stale remote leaves it unverified. A local commit may survive in a branch after removal, but ignored files disappear with the directory. Verify a separate recovery copy and repeat the checks before changing the verdict. When authorized to prepare closure, stop only owned processes. Never force deletion or prune unrelated branches.

## Mark the Orca sidebar

Only for an authorized mark or closure preparation, apply the following decision after the checks above. Use the English prefixes verbatim in every language. A title records the last inspection. Repeat the checks before removal or reuse.

| Evidence | Action | Prefix |
| --- | --- | --- |
| All checks passed from outside, no attached agent or active task | `ready` | 🗑️ Ready to remove |
| All other checks passed and only the reporting session must exit | `after-exit` | 🗑️ Only after exit |
| Blocked, unverified or resumed work on a verified target with an old Stampede mark | `clear` | Restore original naming |

If the workspace identity itself is uncertain, do nothing. For a read-only request, warn about stale marks in the conversation. Never promote a conditional mark just because time has passed.

Use the [bundled helper](scripts/mark.py) from this skill directory. Run it only on the local Orca host, for a secondary Git checkout. Take `address.worktree` (an exact `identity:` selector), `path` and full `head` from `worktree show` and compare with Git. Use the executable resolved by the Orca guide. For example, after confirming only your own session remains, run the equivalent of

```sh
python3 "$skill_dir/scripts/mark.py" after-exit --cli "$executable" \
  --worktree "$selector" --path "$checkout" --head "$head" --session "$session_id"
```

Use your exact `orcaSessionId` from `worktree ps`. Match its `paneKey` to exactly one live agent terminal by joining `tabId` and `leafId` with a colon. A missing session ID, a duplicate match or an orphaned pane blocks `after-exit`. For `ready` or `clear`, replace the action and omit `--session`.

Run `after-exit` directly from the reporting session. The helper can accept one local workspace listener when its PID belongs to the foreground Codex process invoking the helper. It checks the Orca workspace, pane and terminal against the inherited environment and verifies the process with `ps`. Never supply those environment values yourself or exempt a service by name or directory. If ownership cannot be verified, leave the title alone and repeat the full assessment from outside after the session exits. An unavailable scan blocks both marks. Any listener blocks `ready`.

After exit, a terminal close receipt alone cannot establish readiness. For an empty terminal list that disagrees with the workspace summary, `ready` can restart the read-only checks twice. It needs two consecutive consistent observations before writing. If the disagreement persists, report the fields and values from the helper. Compare fresh `worktree ps` and `terminal list` results for the same selector before trying again.

For either positive mark, add `--idle-terminal "$handle"` once per extra shell **only** after confirming it is idle and has no unsaved input or background work. Never exempt an agent. An unknown shell blocks marking. When ignored files exist, supply `--reviewed-ignored` only after checking them and verifying that nothing unique would be lost. Recheck any change before retrying.

The helper checks Orca activity, preserves automatic or fixed naming and verifies the title after writing. It cannot prove delivery, recover ignored files or lock out manual edits. If unsupported, missing, denied or in conflict, give the verdict and report the missing confirmation. Never guess a name, repeat a write blindly, or substitute a board status. Outside Orca, skip marking.

## Hand off each target

For multiple worktrees, check each independently. Return one row per target with path, branch and head, verdict and reason, evidence preserved, observed title or removal state, remaining owner and next step. Separate retained, marked, removed and unconfirmed. Confirm removal from outside with a fresh complete Orca listing and filesystem check. A submitted request, a completed card or a disconnected session proves no removal. If a receipt is missing, reconcile before retrying.
