---
name: proof-driven-development
description: Keeps every claim about a codebase backed by proof - behaviors trace to tests, decisions to sources, rules to checks, speed to benchmarks. Use when changing code in a repository that names this skill, when setting up or auditing guardrails for coding agents, or when creating a behavior catalog, requirements traceability, benchmarks, or a rewrite that must keep behavior. Any stack.
---

# Proof-Driven Development

Agents forget between sessions and take the shortest route to a passing check.
So write down what must hold, and attach proof a machine can check. Label
anything without proof as judgment.

| Claim | Proof |
| --- | --- |
| The system does this | A test that cites the behavior, and ran |
| We chose this | A decision record with a source and a need |
| We always do this | A check that fails on a planted violation |
| It is still fast enough | A benchmark against the previous version |
| This change is safe | Check results, and a review by someone who did not write it |

## Choose the mode

- **Work:** change code in a repository that follows this method. Continue
  below.
- **Assess:** report what a repository has or lacks. Read
  [controls.md](references/controls.md), and change nothing.
- **Adopt:** add controls. Read [adoption.md](references/adoption.md).

With no task, describe the modes and offer a sample prompt for each.

## Work on a change

Scale the steps to the change. Text that cannot affect behavior, such as a
comment or a typo, needs only its own checks: edit, run them, and stop. A refactor changes no behavior, but steps 5 to 8 still apply.

1. **Read** the agent guidance, then only the catalog entries, decision
   records and limits the change touches. Search; do not load a whole catalog.
2. **Define.** Update the catalog before the code when a behavior is added,
   altered or retired, as [entry.md](references/entry.md) says.
3. **Place.** Name the module that owns the behavior, its files, and the
   public interfaces it uses. If it does not fit the chosen architecture, stop
   and ask. If none is recorded, read
   [architecture.md](references/architecture.md).
4. **Decide.** Write a record first for a new dependency, boundary, pattern or
   exception, from [the template](assets/decision-record.md). A boundary or an
   exception needs the owner's agreement, not only a record.
5. **Prove.** Run `test-driven-development` for any logic or behavior change.
   Use the lowest layer that proves it, cite the ID in the test's name, and
   watch it fail for the right reason. Then write the least code that passes:
   reuse an existing function before writing a new one, and delete what the
   change leaves unused.
6. **Measure.** If the change touches a hot path, a query, a payload, a loop
   over user data, a dependency, shipped assets, build settings, startup,
   memory, concurrency or a performance limit, follow
   [benchmarks.md](references/benchmarks.md). If not, say so in the report.
7. **Challenge.** For security, data, money, public contracts, caching,
   failure handling or anything hard to undo, run `doubt-driven-development`.
   This method calls for its reviewer, so start one fresh subagent. If you
   cannot, say the review is still owed. Never count your own second look as
   one. If the review changes measured code, repeat step 6.
8. **Report.** Run the project's full command, and any CI check it leaves out.
   Its tools judge lint, types, dead code and clones: never call one clean from
   reading code. Name a missing tool as unchecked; add none unasked. End
   with `Skipped:` and each step not done and why, or `Skipped: none`.

## Companion skills

These steps rely on skills from Addy Osmani's `agent-skills`. Get each one with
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
