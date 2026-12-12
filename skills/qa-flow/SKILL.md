---
name: qa-flow
description: 'Exercise a user journey in a browser on desktop and mobile, capture evidence and distinguish staging from local coverage. Use for visual QA or requests like ''Test the student flow''.'
---

# Test a real journey

In Orca, follow the bundled `orca-cli` browser guide. For local QA, check `orca ports --json` in the target workspace and match the server to its checkout. Use its browser tab unless a different browser was requested. Confirm the URL after opening it. If another worktree owns the expected port, locate the right server before collecting evidence.

Choose the role, starting data, target build and destination. Verify the deployed revision when possible. A green pipeline for an older commit does not prove which build is live.

1. Follow the visible entry point with realistic test data. Check the final persisted state after reload and after navigating away and back.
2. Repeat at a narrow width such as 390 CSS pixels. Inspect overflow, keyboard focus, sticky controls and whether the main action remains reachable. State when this is viewport emulation.
3. Pick one relevant failure path such as expired access or a failed save. Check that recovery preserves input and a second attempt does not duplicate data.
4. Compare the visible result with the relevant request, console or storage evidence. Redact tokens and personal data. If sign in blocks the path, report the exact boundary reached.

For each failure give build, role, viewport, shortest steps, expected result, actual result and evidence. Distinguish untested from passed. Clean up only disposable data created for this run. Keep QA read only unless changes or test writes are authorized.
