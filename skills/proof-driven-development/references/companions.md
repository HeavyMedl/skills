# Companion skills

From [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills),
MIT licensed. This skill holds what they do not: the catalog, the trace, the
module map, and the link from each claim to its proof.

| When | Run | This skill adds |
| --- | --- | --- |
| A request is too vague to write a behavior | `spec-driven-development` | Each requirement becomes a catalog entry |
| A behavior, constraint or record calls for a test | `test-driven-development` | The ID in the test's name, in each declared layer |
| A change spans several files | `incremental-implementation` | Each slice fits the module map |
| A public or module interface changes | `api-and-interface-design` | The module map and the contract check |
| A library or framework fact decides the design | `source-driven-development` | The source goes in the decision record |
| A decision needs a record | `documentation-and-adrs` | Our template, with practice and need |
| A limit is missing or must be chosen | `constraint-driven-development` | A fault to plant for each limit |
| Something is measured slow | `performance-optimization` | A benchmark before and after |
| A failure has no known cause | `debugging-and-error-recovery` | The missing entry, test or assertion |
| A plan or diff is high risk | `doubt-driven-development` | Behavior IDs as part of the contract |
| Code works but is heavy | `code-simplification` | Catalog tests must stay green |
| A change is ready to merge | `code-review-and-quality` | The trace and benchmark results |
| Input, authentication or stored data changes | `security-and-hardening` | Misuse entries: "If ..., then ..." |
| Interface people use changes | `accessibility-engineering` | Entries for what checks cannot see |
| Pipelines or gates change | `ci-cd-and-automation` | Gate integrity, control 14 |
| Logs, metrics or alerts change | `observability-and-instrumentation` | Signals others read are contracts |
| A behavior or system is retired | `deprecation-and-migration` | Retire the entry, then remove its code |

`documentation-and-adrs`, `incremental-implementation`, `code-simplification`
and `code-review-and-quality` are optional: this skill's steps already cover
records, slices, simplifying and review. Use one when the step needs more help.

## Use them cheaply

- Load one at its step. Finish with it before loading the next.
- A small fix usually needs `test-driven-development` alone.
- Pass a reviewer the diff and the entries it touches, not the whole catalog.

## Get one

Always use the script, even when your agent lists a skill of that name:

```sh
python3 <this skill>/scripts/companion.py test-driven-development
```

It prints the path of the skill's `SKILL.md`. Read that file and follow it. It
fetches the repository once, at one reviewed commit, into the user's cache.
Offline, it falls back to a skill folder and warns that the copy is unverified.
It installs nothing and runs nothing from it. Mention the download in
your report.

If the script fails, as in a sandbox with no network, show the user the command
and wait. Do not continue that step without the skill unless the user agrees.

## When they disagree with this skill

Follow the user first, then the repository's guidance, then this skill, then
the companion. A companion's default threshold is a starting point. Measure
before adopting it.
