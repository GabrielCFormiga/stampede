# The stampede guide

A student starts a 25-minute timer at 09:00. At 09:10 they refresh the page and see 25 minutes again. Issue #42 says the timer should survive a refresh. A recent PR changed how the app saves sessions. Do you still need a fix?

After [setup](01-setup.md), give [`/stampede`](../../skills/stampede/SKILL.md) the issue and a way to check the result. In Codex, use `$stampede` for the same request.

```text
/stampede Check issue #42 against main. Start a 25-minute
timer at 09:00 and reload at 09:10. Does it still end at 09:25?
Show me the evidence. Leave the code and the issue untouched.
```

The agent starts with [evaluate-issue](../../skills/evaluate-issue/SKILL.md) and stops after reporting what it found. [See the routing diagram](routing.md) to learn how the wording changes the choice.

If main already includes the fix, you can stop here. If the timer still resets, follow the example through chapters 2 to 5. The issue and PR numbers are illustrative. Substitute your own links, times and expected behavior.

## Choose a chapter

1. [Set up stampede](01-setup.md) in one checkout and check that your agent can find a skill.
2. [Decide what to build](02-scope.md) when an old issue and a new feature request overlap.
3. [Reproduce the bug and fix it](03-build.md) with a failing check you can run again.
4. [Verify the result](04-verify.md) in the browser, measure a slow page or check a migration.
5. [Review a PR](05-review.md), respond to feedback and decide when to retire the worktree.
6. [Check research, data and contest results](06-research.md) with a source, a shared baseline or an independent solution.
7. [Maintain the library](07-maintenance.md) and test whether a change helps the agent make a better decision.

You can start at any chapter. Prefix the sample prompts with `/stampede` or open an individual skill to give its instructions to your agent directly.

[Back to stampede](../../README.md) | [Set up stampede](01-setup.md)
