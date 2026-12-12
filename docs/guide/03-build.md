# Reproduce the bug and fix it

A student starts a 25-minute timer at 09:00. A refresh at 09:10 gives them another 25 minutes. Start with the symptom if the cause is unknown. If you already have a reliable failing test and an agreed fix, skip to implementation.

## Find where the deadline changes

Use [debug-bug](../../skills/debug-bug/SKILL.md) for a diagnosis.

```text
The timer resets after a refresh in the production build.
Reproduce it locally. Compare the deadline before reload, the value
read from storage and the first value shown on screen. Stop before
editing code.
```

If storage holds 09:25 and the screen counts down to 09:35, look at how the page restores state. If the stored value already says 09:35, trace the write that changed it. If the failure happens only on Back, repeat that navigation sequence. A direct visit exercises a different path.

## Make one behavior pass

Use [implement-issue](../../skills/implement-issue/SKILL.md) once you can describe the expected result.

```text
Fix issue #42 locally. Start a 25-minute timer at 09:00, advance
the test clock to 09:10 and reload. Show the check failing before
the fix and passing after it. Cover an expired timer too.
Keep the current UI. Stop with a diff I can review.
```

Check the failure message first. A missing test fixture tells you nothing about whether the deadline moved. Once the test reaches the actual reset, make the smallest fix and rerun it. Then reload at 09:26 and check that the app does not start a fresh session.

Ask for the focused test results, the project checks and any path that remains untested.

## Continue in another session

Use [write-prompt](../../skills/write-prompt/SKILL.md) when someone else will run the browser check.

```text
Write an English prompt for the next session to verify issue #42.
Include the starting revision, any local edits the next checkout
would miss and the remaining browser checks. Return the prompt only.
```

A commit ID cannot carry uncommitted edits. If the fix is still local, point the next session at the checkout with the changes.

[Previous chapter](02-scope.md) | [Guide](README.md) | [Verify the result](04-verify.md)
