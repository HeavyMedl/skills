# Benchmarks

A test proves that a behavior is right. A benchmark proves that it is still
fast and small enough. Use both: an optimization that breaks a behavior fails,
and a correct change that doubles the cost needs a decision.

The wider practice is called continuous benchmarking. Sources and limits are in
[evidence.md](evidence.md).

For memory, resource lifetime or repeated-use checks, follow
[operations.md](operations.md) through teardown.

## Levels, micro to macro

| Level | Measures | Run it | Misses |
| --- | --- | --- | --- |
| Micro | One function or hot loop | On a change to that code | How parts work together |
| Component | One operation with its queries, payload or render, on fakes | On a change to that operation | Real load and network |
| Macro | A user journey or workload on the built system | Before merge for risky changes, else on a schedule | Which code is at fault |
| Field | What real users get | Always, as a monitor | Anything before release |

A micro gain that does not show at a higher level is not a reason for complex
code. A macro loss needs a lower level to find its cause.

## Decide what needs one

Benchmark what has a reason: a performance promise, a hot path, a query, a
payload, work that grows with user data, a past regression, or a change to
dependencies, shipped assets, build settings, startup, memory or concurrency.
For a dependency, asset or build change, compare at least its size with the
base commit. State a promise as a catalog entry with a
number and a condition:

> When a catalog holds 10,000 products, the search shall run at most 2 queries.

For any other change, write "no performance effect expected" and why. That is
enough.

## Prefer counts to time

Counts give the same answer on every machine, so they can block a change:
queries, upstream calls, allocations, instructions, bytes sent, bundle size,
renders. Put them in ordinary tests, citing the entry's ID.

Time depends on the machine. Shared CI runners add enough noise to hide a real
change or invent one. Block on time only on a stable machine whose noise you
have measured. Otherwise report it.

## Compare two versions

Get the old version from the base commit in a separate `git worktree`, and run
the same benchmark there, even when it is new. A count needs one run of each
version, at each input size. Steps 3 to 6 are for time.

A count that rises against the base commit blocks the change. Fix it, or get
the owner's agreement in a decision record.

1. Use the ecosystem's benchmark tool. It handles warm-up and stops the
   compiler from removing the work.
2. Use realistic input at no fewer than three sizes, such as 10, 1,000 and 100,000.
   Growth matters more than one number.
3. Run the old version against itself. The difference is your noise.
4. Run old and new on the same machine, in the same session, alternating. Take
   at least 10 samples of each, and choose the number beforehand.
5. Compare medians with their spread, using the tool's statistics. For a user
   journey, compare the slow tail too, such as the 95th percentile.
6. Call it changed only when the difference is larger than the noise. Never
   rerun until it agrees.

Report: level, input, samples, old, new, noise, machine, and the commits.

## Gate it

- Set the limit from a measurement. Keep it in `CONSTRAINTS.md` with its
  command and reason.
- Compare with the base commit, not only with the last run. Small losses add
  up, so also compare with the last release on a schedule.
- Prove the gate: add a query, or a delay twice the limit, and watch it fail.
- When a limit fails, find the cause with `performance-optimization`. Accept
  the cost only with a decision record and its own commit.
- To trace a benchmark, have it report JUnit and list `benchmark` as a proof
  layer. Otherwise write `benchmark: <command and limit>` in the entry's Proof.
- Keep the benchmark in the repository, so the next change can run it.

## Do not

- Optimize without a measurement that shows the need.
- Compare numbers from two machines, or from a debug build.
- Benchmark a warm cache and report it as the normal case. Measure both.
- Keep a benchmark nobody reads. Give each one a limit or a decision it serves.
