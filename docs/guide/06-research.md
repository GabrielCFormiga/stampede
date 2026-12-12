# Research, data and contests

Each of these tasks needs a different reference point. Choose the one that can expose a mistake in the result.

## Check a claim against the original

Use [verify-source](../../skills/verify-source/SKILL.md) when a summary, translation or graph node might have lost a condition.

```text
Node 17 says every facility must file a report. Compare it with
table 3 and its footnotes in the original PDF. Give the printed
page, verdict and smallest correction. Leave approval fields alone.
```

If the table covers only new facilities above a threshold, restore both qualifiers. If the scan is unreadable, flag the missing evidence.

## Reconcile two annotation packages

Use [merge-labels](../../skills/merge-labels/SKILL.md) before importing a contributor's edits.

```text
Compare both annotation packages with the last shared export.
List conflicts by clip ID and preview the import in a disposable
copy. Leave the live dataset untouched.
```

If only the incoming transcript changed, it is a candidate for import. If both editors changed clip 18 differently, keep both versions for review. A missing clip alone does not establish a deletion. After an authorized import, preview it again. Accepted IDs should have no pending changes.

## Compare models on the same examples

Use [run-experiment](../../skills/run-experiment/SKILL.md) to check a reported score.

```text
Recompute exact match from the saved predictions for both models
on the same validation IDs. Show invalid and missing outputs,
the scoring rule and the denominator. Do not run new inference.
```

Suppose 90 of 100 answers are correct and 5 are invalid. Excluding invalid answers yields 90/95. Counting them as failures yields 90/100. Apply the agreed rule to both models. Recomputing the score leaves the original inference run unverified.

## Find a counterexample

Use [stress-solution](../../skills/stress-solution/SKILL.md) when a contest solution passes the samples but fails on hidden inputs.

```text
Check my range query solution against a brute force program that
sorts each requested slice. Include duplicate values and singletons.
Use a fixed seed and return the smallest failing input you find.
```

Keep the slow implementation independent. Sharing the optimized solution's index conversion can hide the same off-by-one error in both programs. Save the command, seed and both outputs so the failure can be replayed.

[Previous chapter](05-review.md) | [Guide](README.md) | [Maintain the library](07-maintenance.md)
