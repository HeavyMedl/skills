# Stack: TypeScript, Nuxt and Vue content app

Based on: one server-rendered content app. Checked: 2026-12-15, from its
configuration. Figures are left out on purpose.

| # | Control | Tool | Setting | Runs at | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Behaviors | Markdown catalog, script | Test titles start with IDs | Push, CI | Blocking from test to entry only |
| 2 | Decisions | Markdown records | Records of limited length, each linked from an index | Push, CI | Blocking on links and size |
| 3 | Language | Vale, ESLint | Glossary feeds the rejected terms. Exported functions need an approved verb | Push, CI | Blocking |
| 4 | Consistency | Prettier, ESLint, Stylelint, `nuxt typecheck` | No warnings. Typed lint rules. Casts need a reason | Commit, push, CI | Blocking |
| 5 | Architecture | `no-restricted-imports`, codegen `--check`, bundle script | No server types in the app. No authoring code in the customer bundle | Push, CI | Blocking |
| 6 | Reuse | knip, jscpd | Default and production modes. 50 tokens, no baseline | Commit, push, CI | Blocking |
| 7 | Growth | Script, `CONSTRAINTS.md` | Measured limits and a dependency allowlist | Push, CI | Blocking |
| 8 | Tests | Vitest, Storybook, Playwright | Unit, component, story, system and visual on fakes | CI. Unit and component also on push | Blocking |
| 8 | Failure and dev-server tests | Playwright | Fresh app per failure case | CI | Advisory until 30 clean runs |
| 9 | Test strength | Vitest coverage, Stryker | Coverage floors per metric. A mutation score floor | Push and CI. Mutation on a schedule | Blocking, scheduled |
| 10 | Contracts | GraphQL Code Generator, Zod | Documents checked against the live schema, and again on the merged result | Push, CI | Blocking on the main branch |
| 11 | Supply chain | pnpm, image digests, Semgrep | 7-day release age, no trust downgrade, frozen lockfile | Install, CI | Pins block. Pipeline scan is advisory |
| 12 | Users | axe | WCAG 2.1 A and AA rules | CI | Blocking |
| 13 | Delivery and runtime | Playwright smoke, semantic-release, tracing, structured logs | Smoke before traffic. A person starts production. Last good page on failure | Deploy | Blocking |
| 14 | Gate integrity | Script | Blocking jobs must exist and stay required. Limits change in their own commit | Push, CI | Blocking |
| 15 | Speed and size | Bundle script, Lighthouse | Gzipped entry JavaScript limit. No microbenchmarks found | CI | Bundle blocks. Lighthouse is advisory |

## Single command

`pnpm verify` runs every local check. These run in parallel: format, lint, styles,
types, repository checks, limit history, dead code, clones, links and
vocabulary. Then tests with coverage, the build with its bundle check, and the
schema contract run in order. The push hook and CI both use it.

## Architecture

The framework's own structure, split by runtime: `app/` for the browser and
rendering, `server/` for delivery and upstream calls, and `shared/` for what
both use. It is one package, because nothing in it ships separately. Upstream
services sit behind adapters in `server/`. Import rules hold the split. The
catalog groups behaviors by area, and no check ties an area to a folder.

## Techniques

**Types and boundaries**

- Generate upstream types from the live schema, and keep them on the server.
  An ESLint import rule stops the app from using them.
- Give each kind of type one home by runtime: generated, shared, app or
  server. A `no-restricted-syntax` rule rejects an exported type elsewhere.
- Build query variables as literals of the generated type, so an extra
  variable fails the type check.
- Mark a model field with no source in the schema as `@candidate`. A unit test
  fails if real data ever sets one.

**Tests**

- Give each layer one Vitest or Playwright project, folder and CI job. The
  catalog uses the same layer names.
- Run the built app against `node:http` fakes on free ports. Each fake can
  answer, fail, stall or reset, so failure tests use the real client.
- Share one fixture set between unit tests, stories and system tests.
- Make each story a test. Its play function covers behavior, and axe covers
  accessibility.
- Take screenshots only in the pinned Playwright image.

**Delivery**

- Put the build ID in the key of a stored fallback page, so no page outlives
  the code that made it.
- Send every upstream call through one client with the same timeout, retry and
  circuit rules. Log one event when a fallback serves.
- Give each setting one name, one reader and one time it is read: build or
  start.

**Rewrite**

- Compare old and new with one Playwright suite. It records a normalized
  signature of each page (status, headers, head tags, headings, component
  order), then screenshots at four widths.
- Run the old app against itself first. Then plant a change and watch the
  suite fail.
- Delete the comparison after cutover. The permanent tests hold the behavior.

**Agents and review**

- Keep one `AGENTS.md`, at most 200 lines and 16 KiB, with both checked by a
  script. It points to checks and does not repeat their rules.
- Review in parts of about 1,000 changed lines, with a different model from
  the author where possible. Check each finding in the source.

## Lessons

- **Make the advisory checks block.** The previous version had coverage floors
  no job ran, documentation rules that only warned, and dead-code findings
  that never failed. All looked like controls.
- **Accept no clone baseline.** A copied security list entered through the
  baseline, and nothing flagged it.
- **Scan by meaning at review.** Token matching misses renamed copies. A local
  embedding model finds candidates, and a person or agent judges them. It is
  too noisy to be a gate.
- **Run dead-code checks in production mode too.** Otherwise an export that
  only a test uses looks used.
- **Schedule full mutation runs.** They take too long for each change.
  Excluding static route documentation kept the score meaningful.
- **Control time.** Failure tests were flaky because a one-second window was
  shorter than a slow page. Fake clocks in unit tests, and long windows in
  system tests, fixed them.
- **Fail system tests on fallback events.** A cached page otherwise passes as
  a fresh one.
- **Use one runner per job.** One browser runner replaced two, along with a
  large custom harness.
- **Limit parallel work in CI.** Static tools and test workers together ran
  out of memory.
- **Check external links outside the gate.** Every blocking failure came from
  someone else's site.
- **Know what a visual threshold hides.** At 1% of pixels, a heading could
  move 24 pixels and pass.

## Known gaps

- **Tracing ran one way.** A test had to cite an entry, but an entry with no
  test passed, and declared layers were not checked.
- **Entries were too large** and had no revision, so one citation could cover
  part of a changed behavior.
- **Citations were read from source,** so a skipped test still counted.

Run with JUnit reports, this skill's trace script covers these.

## Lint evidence and additions

A second inspection used [ESLint](https://eslint.org/docs/latest/use/command-line-interface)
`--print-config` on Vue and server TypeScript. Both registered Vue, Nuxt,
TypeScript ESLint, Import, JSDoc and Perfectionist and rejected nested
ternaries. Rules included consistent type imports, JSDoc public API, parameter and return warnings and Perfectionist natural ordering for imports, members, keys and enums. Neither enabled [complexity](https://eslint.org/docs/latest/rules/complexity)
or SonarJS rules. A separate CI scanner leaves server rules unverified.

For Stage 3 configure that rule and [sonarjs/cognitive-complexity](https://github.com/SonarSource/SonarJS)
from eslint-plugin-sonarjs. Verify both limits. Recheck `knip` and
[`knip --production`](https://knip.dev/features/production-mode) before
relying on row 6. The second inspection did not confirm Knip.
