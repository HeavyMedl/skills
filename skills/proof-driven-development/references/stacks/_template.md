# Stack: <language, framework and kind of app>

Based on: <one project, or documentation only>. Checked: <date>.

Apply [static analysis](../static-analysis.md). List effective rules, both complexity measures and unused code scopes by language.

| # | Control | Tool | Setting | Runs at | Status | Fault planted |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Behaviors | | | | | |
| 2 | Decisions | | | | | |
| 3 | Language | | | | | |
| 4 | Consistency | | | | | |
| 5 | Architecture | | | | | |
| 6 | Reuse | | | | | |
| 7 | Growth | | | | | |
| 8 | Tests | | | | | |
| 9 | Test strength | | | | | |
| 10 | Contracts | | | | | |
| 11 | Supply chain | | | | | |
| 12 | Users | | | | | |
| 13 | Delivery and runtime | | | | | |
| 14 | Gate integrity | | | | | |
| 15 | Speed and size | | | | | |

## Single command

<The command, its steps in order, and its measured time.>

## Lessons

<What failed or surprised you, and what you changed. Leave this empty at first.>

## Known gaps

<Controls that are missing, advisory or unproven.>

## Effective lint rules by language

For each row below, record the rule or tool, severity, files checked,
exception, fault diagnostic and enforcement point. Explain every gap.

- Public API documentation, parameter names and return values
- Import grouping, duplicate imports and safe declaration ordering
- Framework conventions, type safety and nested conditionals
- Cyclomatic and cognitive complexity with separate function limits
- Unused local names, exports, files, assets and dependencies in both modes
- Duplicated code and baseline debt
