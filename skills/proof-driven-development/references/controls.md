# Controls

## Assess a repository

Change nothing. Judge from configuration, documents and past CI runs. Do not
plant faults, and do not run commands that write files. "Prove it" below is for
adoption.

1. Find the stack, commands, hooks, CI jobs, docs and agent guidance. Read
   the configuration. Do not infer a control from a dependency's name.
2. For each control below, record the tool, its threshold, where it runs, and
   one status:
   - **Blocking:** a violation stops the change.
   - **Advisory:** it reports but stops nothing.
   - **Manual:** it runs only when someone remembers.
   - **Prose:** it is written down, with no check.
   - **Missing** or **not applicable**, with the reason.
3. Look for controls that only appear to work: allowed failures, warnings
   nobody reads, thresholds no job runs, and checks that skip files.
4. Report the table, the three gaps with the highest risk, and one next step.
   Say what you did not check.

## The questions

Fifteen questions to ask of any repository. "Prove it" is the fault to plant.
Scale them to risk with [adoption.md](adoption.md).

| # | Question | Control | Prove it |
| --- | --- | --- | --- |
| 1 | What must it do? | Behavior catalog, traced to tests | Remove a test. Cite an unknown ID in a known area |
| 2 | Why is it this way? | Decision records, linked from an index | Add a record with no link to it |
| 3 | What do we call things? | Glossary, naming rules, vocabulary check | Use a rejected term |
| 4 | Is the code consistent? | Formatter, effective lint profiles, type checker | Add an unsafe type or an unformatted file |
| 5 | Does the architecture hold? | Module map, import rules, generated-file checks, output checks | Import one module's internals into another. Edit a generated file |
| 6 | Is anything unused or copied? | Unused symbols, files and dependencies, clone detection | Add an unused export and a pasted block |
| 7 | Is it growing without reason? | Cyclomatic and cognitive limits, size, dependency approval | Add an unlisted dependency |
| 8 | Does it work? | Layered tests on fakes | Break one behavior per layer |
| 9 | Would the tests notice a fault? | Coverage floor, mutation testing | Remove an assertion |
| 10 | Do outside contracts hold? | Schema and consumer contract checks | Rename a field, event or metric |
| 11 | Can we trust what we build with? | Lockfile, pinned tools, dependency, secret and code scans | Use a test secret the scanner documents |
| 12 | Can everyone use it? | Accessibility checks | Remove a label |
| 13 | Is it safe to ship and run? | Smoke test, approval, rollback, fallbacks, signals, runbook | Fail an upstream. Roll back a test release |
| 14 | Can the controls be weakened? | Gate checks, separate limit changes, fresh review | Make a blocking job optional |
| 15 | Does it stay fast and small? | Benchmarks from micro to macro, limits on counts and sizes | Add a query, or a delay twice the limit |

## Notes

**1. Behaviors.** See [behavior-catalog.md](behavior-catalog.md).

**2. Decisions.** One question per record: constraints, evidence, options,
decision, cost and proof. Supersede an old record and keep it. Use
[the template](../assets/decision-record.md).

**3. Language.** One term per concept, with the synonyms it replaces. Give
each function verb one meaning. Agents copy the names they see, so drift
spreads.

**4. Consistency.** Every rule is an error or off. Fail on unused
suppressions, and require a reason on the rest. Run fast checks on commit, and
slower typed checks before push.

**5. Architecture.** Map the modules and which may depend on which. See
[architecture.md](architecture.md). Then list what must never cross: secrets into clients, internal
types into public contracts, unpublished data into public responses, and
authoring or debug code into customer builds. Check the build output as well
as the imports. Verify [dependency direction, cycles and overlapping work](fitness.md)
with separate faults where applicable. Report which checks block changes
and which depend on review.

**6. Reuse.** Review similar logic that token matching can miss.
Offer [optional semantic clone review](static-analysis.md#optional-semantic-clone-review)
when the stack supports it. Check production code apart from tests, or
test-only exports look used.

**7. Growth.** Count what tends to sprawl: files, lines, exports,
dependencies, scripts, CI jobs and docs. Search for a simplification before
raising a limit. Never drop a behavior or a check to fit.

**8. Tests.** Keep one home for fixtures, typed or validated against the real
schema. Control the clock in place of waiting. Pin the environment for
screenshots. Add failure cases: slow, down, invalid and partial upstreams.

**9. Test strength.** Coverage shows what ran. Mutation testing shows what
would be noticed. Run it on changed files, or on a schedule.

**10. Contracts.** Include the ones others read from you: log event names,
metrics, page markup, URLs and headers. Check the merged result as well as the
branch.

**11. Supply chain.** Wait a few days before taking a new release, and limit
install scripts. Keep versions that must match under one check.

**12. Users.** Automated accessibility checks find only some problems. Say
what still needs a person.

**13. Delivery.** Test the deployed build before it takes traffic. Record the
revision. Alert on what users feel, and give each alert an action.

**14. Gate integrity.** A check should confirm that blocking jobs exist and
cannot be optional. CI repeats local hooks, because hooks can be skipped.

**15. Speed.** Block on counts, and report time unless the machine is stable.
See [benchmarks.md](benchmarks.md).

## Agent guidance

Keep one short file for all agents. Include what it must do, what it must
never do, the one command, and judgment rules no check can hold. Leave out
folder maps, dependency lists and anything a command can answer. Check its
size, links, paths and commands.

## Verification table

Apply [static analysis](static-analysis.md). Use one row per distinct scope. Keep the answer short for routine work.

| Scope | Tool and setting | Files or targets actually checked | Result | Where enforced |
| --- | --- | --- | --- | --- |
| Example formatter | Project command in check mode | Two production modules, no tests | Passed locally | CI run unverified |

- Report formatting, lint, types, dead code, clones, architecture, coverage
  and tests separately. A formatter does not lint. A compiler warning covers
  only the cases it checks. Passing tests do not measure coverage.
- Check discovery on a real file for each language. Look for hardcoded lists,
  stale reports, empty globs and accidental exclusions. Distinguish generated
  code from owned code. Check that an added source file would be included.
- Record thresholds and baseline debt. A check that blocks new findings
  can still have old findings. Report the count and the scope.
- For hooks, verify activation as well as file presence. For CI, distinguish
  a workflow in the working tree, a job run on the revision and a required
  check on the protected branch. Say which evidence is unavailable.
- Identify the highest risk gaps and the smallest next change. A request for
  an audit alone does not authorize changing a project.
