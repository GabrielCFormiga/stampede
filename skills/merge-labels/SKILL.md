---
name: merge-labels
description: 'Reconcile annotation packages, media clips, transcripts and label tables without losing concurrent edits. Use for dataset imports or requests like ''Merge these annotations''.'
---

# Reconcile annotations

Locate the shared baseline and stable sample IDs. Inventory the incoming package without overwriting live files. Reject unexpected paths, duplicate IDs and unknown dataset versions. Compare content digests rather than timestamps.

Build a three way comparison per sample.

| Local and incoming relative to baseline | Action |
| --- | --- |
| Neither changed or both agree | Keep one copy |
| Only incoming changed | Propose import |
| Only local changed | Preserve local |
| Both diverged | Hold for review |

Treat a missing file as unknown unless the format records an explicit deletion. Without a common baseline, keep differing versions separate. Treat the media, transcript, alignment and derived label row as a unit.

Stage an authorized import in a disposable copy. Verify paired media durations, frame boundaries, encoding, tokenizer version and split membership. Regenerate derived labels through the project tool. Compare counts per contributor and list conflicts by ID.

Before applying, verify local digests still match the preview and preserve a recovery copy. Reopen a changed sample and repeat the import in preview mode. Expect zero new changes for accepted IDs.
