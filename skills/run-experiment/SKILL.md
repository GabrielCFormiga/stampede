---
name: run-experiment
description: 'Design, run or reproduce an NLP benchmark or model comparison with a fixed split and run manifest. Use for requests like ''Run the evaluation'' or to check published metrics.'
---

# Run a reproducible experiment

State the hypothesis, comparison, unit of analysis and scoring rule before reading outcomes. Inspect project configs, dataset license, split IDs, deduplication and the existing runner. Check for overlap across translations, templates and near duplicates. Keep the held out test set out of tuning.

Start with a tiny balanced sample. Verify prompt rendering, label order, parsing, truncation and aggregation by hand. For paired scenarios, keep related examples together and confirm which answer is expected in ambiguous and disambiguated contexts.

Record a run manifest in the project's output area.

```yaml
revision: working-tree
data_digest: pending
split: validation
seed: 17
model_revision: pending
prompt_version: pending
decoding: greedy
metric: exact-match
```

Replace examples with actual values, include the resolved config, environment, command, run ID and dirty patch digest if applicable. Record nondeterministic settings. Check budget and device availability before scaling. Keep raw inputs and predictions private.

Reconcile expected, completed, invalid and missing IDs. Compare models on the same examples. Report denominators, failure handling and subgroup counts. Distinguish reproducing a score from recomputing it on supplied outputs.
