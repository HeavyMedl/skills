# Stack: C++ game with a Godot client and Python tooling

Based on one local desktop prototype, checked 2026-12-15.
This is a starting point for [static analysis](../static-analysis.md).
Measure the project's own limits. Hosted execution and mobile builds are unverified.

| # | Control | Tool | Setting | Runs at | Status | Fault planted or probe to run |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Behaviors | JUnit tracer | Distinct reports per layer | Full | Local | Reuse one report |
| 2 | Decisions | Index check | Link each decision | Quick | Local | Remove link |
| 3 | Language | Glossary | Review terms | Review | Manual | Rename a concept |
| 4 | Consistency | See profiles below | Check owned files | Both | Local | Introduce nested conditional |
| 5 | Architecture | Include policy | Engine isolated to client | Quick | Local | Import binding in rules |
| 6 | Reuse | Cppcheck, Vulture, jscpd | Production and test scopes, clone fingerprints | Both | Partial | Leave unused function |
| 7 | Growth | Lizard, clang-tidy, dependency hashes | Function and file budgets | Both | Local | Add decisions and nesting |
| 8 | Tests | CTest, pytest | Reject empty and skipped suites | Full | Local | Skip case |
| 9 | Test strength | gcovr, selected source mutations | Unit line floor, assertion required | Full | Partial | Alter score |
| 10 | Contracts | Engine smoke test | Load real extension | Full | Partial | Break binding |
| 11 | Supply chain | Gitleaks, locked tools | Current files | Quick | Partial | Synthetic token |
| 12 | Users | Seeded captures | Compare themes | Manual | Partial | Change palette |
| 13 | Delivery and runtime | Sanitizers | Portable targets | Full | Partial | Invalid memory access |
| 14 | Gate integrity | Workflow tests | Required command on both events | Full | Partial | Allow failure |
| 15 | Speed and size | Device benchmarks | Frame time and package size | Release | Gap | Regress frame budget |

## Single command

Expose quick and full modes of one command. Check a staged snapshot on commit.
Run quick checks, build, analysis, tests, trace, sanitizers, coverage and
mutations on push. Measure cold and warm times separately.

## Profiles

- C++: run clang-format, warnings as errors and clang-tidy against the
  compilation database. Inspect enabled checks. Include analyzer, bug-prone,
  unused-parameter, nested conditional and [cognitive complexity](https://clang.llvm.org/extra/clang-tidy/checks/readability/function-cognitive-complexity.html)
  diagnostics. Record macro handling. Compare owned sources to build targets.
- Run [Cppcheck](https://cppcheck.sourceforge.io/manual.html) with
  `--enable=unusedFunction` over production sources, then include tests.
  Model registration macros. Explain individual callback suppressions.
- Check scripts with [GDToolkit](https://github.com/Scony/godot-gdscript-toolkit)
  and the engine's script checker. Load scenes in integration tests.
  Use [Ruff](https://docs.astral.sh/ruff/linter/) for Python lint and format
  plus [Vulture](https://github.com/jendrikseipp/vulture) for unused names.
- Use [Lizard](https://github.com/terryyin/lizard) for cyclomatic complexity.
  Prove parser support per language with small fixtures. Check
  [jscpd](https://github.com/kucherenko/jscpd) token counts for each format.

## Lessons and known gaps

An engine can call code absent from the static call graph. Verify registrations
at runtime. Unused functions do not cover orphan assets, unused packages or
all dead script code. Lock hashes detect changes, not dependency usage.
C++ cognitive analysis leaves other languages uncovered. Unit coverage for
portable rules says nothing about rendered frames or mobile input latency.

## Documentation and ordering

Check public headers with [Doxygen](https://www.doxygen.nl/manual/config.html).
Enable WARN_IF_UNDOCUMENTED, WARN_IF_DOC_ERROR, WARN_IF_INCOMPLETE_DOC and
WARN_NO_PARAMDOC. Fail on warnings. Document file and namespace scope so
free functions are checked. Test a mismatched parameter and a missing return.
Use Ruff D100 through D103 for public Python docstrings and I for imports.
Use clang-format SortIncludes and GDToolkit class definition ordering.
Preserve C++ data member, enum and initializer order. Verify framework
callbacks separately. These checks cannot establish documentation accuracy.

## Semantic clone example

One option is [jscpd](https://github.com/kucherenko/jscpd) with
[Ollama's local embeddings API](https://docs.ollama.com/api/openai-compatibility).
Check the installed CLI with `jscpd --help` and `jscpd --semantic-models`.
Version 5.4.2 supports C++ and Python here. Keep GDScript on token checks.
With the model already pulled and a trusted local server running, try this
on selected source roots in a clean environment without API keys or proxies.

```sh
jscpd --semantic --kind semantic --semantic-url http://127.0.0.1:11434/v1 \
  --semantic-model unclemusclez/jina-embeddings-v2-base-code \
  --format cpp,cpp-header,python --min-tokens 50 --fail-on-empty src/
```

A local trial matched two related sound generators. It also paired a
sound generator with a display animation. Review each pair before acting.
Do not infer accuracy on other projects from this trial.
