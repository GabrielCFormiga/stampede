---
name: stress-solution
description: 'Check a competitive programming solution, generator or contest package against a small brute force oracle. Use for contest QA or requests like ''Find a counterexample''.'
---

# Find a counterexample

Read constraints, indexing, tie rules, integer ranges and the checker contract. Derive the expected complexity from the largest valid input. Compile in the judge's language mode and isolate outputs in a temporary directory.

Write an independent slow oracle for tiny cases. For a range order statistic, sort the requested slice directly. Avoid reusing the optimized indexing helper. Verify both programs against the samples first.

Enumerate small legal cases, then generate a bounded seeded batch. Bias toward duplicates, singleton ranges, extremes and transitions between test cases. Apply per case timeouts. For multiple valid answers, check feasibility and objective value with the judge's tolerance.

On disagreement, save the seed, input, outputs and command. Shrink by removing operations and reducing values while preserving validity and the same failure. Explain the broken invariant. If fixing, rerun the minimized case, the original seed and a maximum size smoke test.

For contest packaging, unpack the candidate in a clean directory and verify input and answer pairs, ordering, checker and limits. Keep solutions and hidden cases out of contestant files.
