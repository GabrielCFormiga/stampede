---
name: update-obsidian
description: 'Reconcile project notes and team tasks in an Obsidian vault against issues, PRs and recent decisions. Use for session handoffs or requests like ''Update the open tasks in Obsidian''.'
---

# Reconcile project notes

For an Orca session, reconcile the linked PR or issue with the actual revision before recording progress. Keep the durable URL, decision and next check in Obsidian. Omit terminal handles, local worktree paths and raw transcripts. A sleeping or closed session says nothing about delivery.

Find the requested vault and project index. Identify manually maintained notes, generated mirrors and read only context. Check timestamps and generator ownership. Prefer the durable source when a scheduled sync would overwrite edits.

Match items by issue link, PR number or stable task ID before comparing titles. Recheck current state. Separate merged, deployed and verified. A merged fix with a pending mobile check still has an open task.

Preserve headings, frontmatter, links, checkboxes, personal wording and unrelated notes. Change the smallest relevant block. Keep one canonical task and link from other views. Leave disputed facts open with the source and next check. Avoid copying private conversations into project files.

Read again just before writing. If a sync changed the file, reapply against the new text. Verify the diff and run a second comparison to detect duplicate tasks. Report completed items, remaining owners and any note that will be regenerated.
