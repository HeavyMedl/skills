---
name: proof-driven-development
description: Keeps every claim about a codebase backed by proof - behaviors trace to tests, decisions to sources, rules to checks, speed to benchmarks. Use when changing code in a repository that names this skill, when setting up or auditing guardrails for coding agents, or when creating a behavior catalog, requirements traceability, benchmarks, or a rewrite that must keep behavior. Any stack.
---

# Proof-Driven Development

Tie each claim to a check. Label untested judgment.

| Claim | Proof |
| --- | --- |
| The system does this | A test that cites the behavior, and ran |
| We chose this | A decision record with a source and a need |
| We always do this | A check that fails on a planted violation |
| It is still fast enough | A benchmark against the previous version |
| This change is safe | Check results, and a review by someone who did not write it |

## Choose the mode

- **Work:** change code. Continue below.
- **Assess:** report what a repository has or lacks. Read
  [controls.md](references/controls.md), and change nothing.
- **Adopt:** add controls. Read [adoption.md](references/adoption.md).
- For audits, adoption and lint changes read [static analysis](references/static-analysis.md).

With no task, describe the modes and offer a sample prompt for each.

## Work on a change

For text-only edits without behavior changes, run only relevant checks.
Refactors still need steps 5 to 9.

Before builds or tool runs, follow [operations.md](references/operations.md).

1. **Read** the agent guidance, full command and CI scope. Read the affected
   catalog entries, decision records and limits. Search by topic.
2. **Define.** Catalog new, changed or retired behaviors before code as [entry.md](references/entry.md) says.
3. **Place.** Name the owning module, files and public interfaces used.
   Read [architecture.md](references/architecture.md) when the structure is
   undocumented or you are choosing or changing the project layout.
   Stop and ask on architecture conflicts.
4. **Decide.** Write a record first for a new dependency, boundary, pattern or
   exception, from [the template](assets/decision-record.md). A boundary or an
   exception needs the owner's agreement, not only a record.
5. **Prove.** Run `test-driven-development` for any logic or behavior change.
   Cite the ID in the lowest adequate test. See it fail for the right reason.
   Reuse existing code, write the least that passes, and remove dead code.
6. **Measure.** If the change touches a hot path, a query, a payload, a loop
   over user data, a dependency, shipped assets, build settings, startup,
   memory, concurrency or a performance limit, follow
   [benchmarks.md](references/benchmarks.md). If not, say so in the report.
7. **Challenge.** For security, data, money, public contracts, caching,
   failure handling or anything hard to undo, run `doubt-driven-development`.
   This method calls for its reviewer, so start one fresh subagent. If you
   cannot, say the review is still owed. Never count your own second look as
   one. If the review changes measured code, repeat step 6.
8. **Verify and clean up.** Run the full command and any CI checks it omits.
   Recheck memory, remove scratch files and stop owned jobs.
9. **Report.** Include scope by language, resource use and cleanup gaps.
   Separate local, hosted and required checks. Name missing
   or empty checks for lint, types, dead code and clones. Never infer a pass.
   Add tools only as agreed. For audits and adoption use the
   [verification table](references/controls.md#verification-table).
   End with `Skipped:` and each omission and reason, or `Skipped: none`.

## Companion skills

Fetch each triggered Addy Osmani companion with
`python3 <this skill>/scripts/companion.py <name>`, read the file it prints, and
follow it. Not a listed skill of the same name, which may be another author's,
and not from memory. Load each at its trigger, never in advance: each costs
2,000 to 5,500 tokens.

| Trigger | Skill |
| --- | --- |
| A behavior, constraint or record calls for a test | `test-driven-development` |
| The request is too vague to write a behavior | `spec-driven-development` |
| A limit is missing, or must be chosen | `constraint-driven-development` |
| A benchmark or limit shows something slow | `performance-optimization` |
| A public or module interface changes | `api-and-interface-design` |
| A plan or diff is high risk | `doubt-driven-development` |
| A test or build fails for an unknown reason | `debugging-and-error-recovery` |

Read [companions.md](references/companions.md) if the script fails, or when
the change touches input, authentication, stored data, user interface,
pipelines, telemetry, retirement or an unfamiliar library. Do not skip a
missing skill. This skill wins where the two disagree.

## Read only when needed

- [behavior-catalog.md](references/behavior-catalog.md): to annotate code,
  trace, build a catalog or plan a rewrite.
- [architecture.md](references/architecture.md): also to choose a structure, or
  add a module or a slice that has no close example.
- [principles.md](references/principles.md): when a choice is unclear.
- [evidence.md](references/evidence.md): when asked for the research.
- [stacks/](references/stacks/): one file, to map controls to a stack.

[`trace_behaviors.py`](scripts/trace_behaviors.py) checks a catalog against
tests and code in any language. Run it with `--help`; skip its source.

## Never do these to get a pass

- Weaken, skip or delete a check or test. Never raise a limit in the same
  commit as the change that broke it.
- Suppress a finding without a written reason.
- Cite a behavior that the test does not assert.
- Bypass hooks, or add an exception to an architecture rule without the
  owner's agreement.
- Change a behavior to match the code without the user's agreement.
- Rerun a benchmark until it agrees.

If a check is wrong, say so, and fix it as its own change.
