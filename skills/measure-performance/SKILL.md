---
name: measure-performance
description: 'Measure a slow route, bundle, job or service against a repeatable baseline. Use for latency regressions, performance targets or questions like ''How much data does this route load?'''
---

# Measure a performance change

For parallel Orca worktrees, confirm which server belongs to each checkout with the bundled `orca-cli` guide and `orca ports --json`. Run comparisons sequentially on the same host. Record competing builds or model runs that may distort timings.

Define the workload, metric, target and a correctness constraint. Fix the revision, build mode, hardware, data, cache state and concurrency. Separate cold startup from warm repeats. Record sample count and spread. Avoid tail claims from a handful of observations.

For a web route, measure a direct visit and client navigation separately. Inspect actual resource timing and a build manifest. Separate transferred bytes, decoded bytes and execution time. A shared chunk may be fetched only on the first visit. Check cache hits and missing cross origin timing before treating zero bytes as free.

For a service, pair latency with throughput and errors. Use local fixtures by default. Run load only on an approved target with a bounded rate, duration and stop condition.

Profile the dominant cost. Test one explanation with the same workload. Repeat the baseline if the change is smaller than natural variation. Keep an improvement only when behavior is preserved. Return the command, conditions, before and after values, uncertainty and next bottleneck.
