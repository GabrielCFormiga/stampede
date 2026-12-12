# Verify the result

Choose the check that answers the open question. A browser run can show whether a student kept their remaining time. Measuring page weight or replaying a migration only helps if those parts of the change are in doubt.

## Does the student keep the same deadline?

Use [qa-flow](../../skills/qa-flow/SKILL.md) with a test account and a build you can identify.

```text
On staging, use the disposable student account to start a 25-minute
timer. Record the deadline. Wait a minute, reload, then leave the
page and come back. Repeat at 390 CSS pixels. Show the build,
the remaining time and whether the main control stays reachable.
```

Compare the deadline across steps. The displayed time should decrease while the deadline stays fixed. If the flow saves to a server, try a failed save and a retry with disposable data. Check for duplicate sessions.

Report desktop and narrow viewport results separately. A 390 px browser viewport is emulation. If staging blocks sign-in, record that boundary. A passing local run still leaves staging open.

## Why does the first visit feel slow?

Use [measure-performance](../../skills/measure-performance/SKILL.md) when the timer works but the page takes too long to open.

```text
Compare a cold visit to the timer with navigation from the dashboard
on the same production build. Report transferred bytes and time
until the timer is usable. Repeat each case and show the spread.
```

A shared script may load on the dashboard before the timer opens. Inspect the requests for both paths. To evaluate a proposed fix, compare cold visits against cold visits and warm visits against warm visits. Keep the data and build settings fixed. Confirm the timer still restores the right deadline.

## Did the right migration run?

If the change saves deadlines on the server, use [check-migration](../../skills/check-migration/SKILL.md) when two branches picked the same migration version.

```text
Compare the migration on this branch with main and the staging
history. Check whether the deadline column and its permissions exist.
Test a clean replay and an upgrade with existing sessions on disposable
databases. Leave staging unchanged.
```

A history row that records only the version leaves the SQL unknown. Check the actual schema before choosing a correction. A fresh install can pass while an upgrade fails on an existing row.

[Previous chapter](03-build.md) | [Guide](README.md) | [Review a PR](05-review.md)
