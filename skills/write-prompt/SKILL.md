---
name: write-prompt
description: 'Turn a dictated request or previous session report into a verified English prompt for another agent. Use for requests like ''Write a prompt'' or ''Prepare a handoff for the next session''.'
---

# Write a handoff prompt

For an Orca handoff, include the repository, issue or PR URL, expected base and starting revision. Say whether the recipient owns delivery or should return findings to a coordinator. Describe uncommitted context that another worktree cannot see. Keep local workspace addresses and session handles out of the reusable prompt.

Read only. Resolve transcription errors by matching issue titles, paths, symbols and project terms. Check the latest revision and separate decisions from claims made by the previous session. Leave ambiguous names explicit if choosing one would redirect work.

Return one pasteable prompt in English unless requested otherwise. Keep exact UI labels and quotes in their source language. Use paths relative to the repository and omit credentials, machine names and private notes.

```text
Goal
Make the countdown survive a refresh without extending the deadline.

Starting point
Read the project instructions. Locate the timer store and the reload path.
The previous report claims storage works. Verify it before changing anything.

Scope
Keep the current UI and storage key. Work locally. Leave unrelated edits intact.

Acceptance
Start a timer, advance the clock, reload and compare the displayed deadline.
Cover expired sessions. Report the changed paths and results of the project checks.
```

Replace the example with verified context. Preserve the requested level of autonomy and the stopping point. Writing a prompt grants no permission to dispatch it.
