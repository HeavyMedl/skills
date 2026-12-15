# Adoption

1. Assess first, with [controls.md](controls.md). Agree on the risk level and
   stage with the user.
2. Apply [static analysis](static-analysis.md) by stage. Prefer a tool already installed,
   then the ecosystem's standard tool, then a small script. Check current
   official documentation before you configure it.
3. Show the proposed tools, dependencies and limits. Reuse explicit approval
   already given. Ask only about unresolved scope. Record what stays local.
4. Add one control at a time. Baseline existing violations, and block new
   ones.
5. **Prove each control.** Plant a violation and watch the check fail. Remove
   it and watch the check pass. Confirm the intended diagnostic, not just
   a failing exit code. Use disposable copies for fault probes. Confirm the
   full command propagates failures and fails on missing inputs. Until then,
   call the control unproven.
6. Put every local check behind one command. Hooks, CI and agents all run it.
7. Record each tool choice and limit in a decision record.
8. Name `proof-driven-development` in the repository's `AGENTS.md`, and check
   that each agent in use reads that file. If this skill came as a plugin, its
   hook then holds each agent's first edit until it has seen a
   reminder. Without the plugin there is no hook, so do not report one.
   Some agents start a subagent only when told to. Ask the owner whether to add:
   "For high-risk changes, start one subagent for the `doubt-driven-development`
   review without asking." Without it, the review is reported as owed.

It is done when every active behavior has proof or is a listed gap, every new
gate has failed once on a planted violation, and the one command passes locally
and in CI. When publishing is outside scope, finish local verification and
mark hosted enforcement unverified. Do not push as a side effect of adoption.

## Stages

Add controls in stages. Stop where the risk stops.

| Stage | Add | Enough for |
| --- | --- | --- |
| 1. Feedback | One command, formatter, linter, types, tests, secret scan, hooks, CI, short agent guidance | Prototypes and scripts |
| 2. Memory | Behavior catalog with tracing, decision records, architecture map, glossary | Anything more than one session or person will change |
| 3. Restraint | Dead code, clones, cyclomatic and cognitive complexity, size limits, dependency allowlist, import rules | Code that agents change often |
| 4. Proof | Mutation testing, contract checks, benchmarks, failure tests, deployed smoke, gate checks | Production services |

Security, accessibility and data rules follow the product's exposure, not the
stage. A public prototype that takes payments needs them on day one.

## New repository

1. Build one thin slice that works from end to end, with one real test in each
   layer it needs.
2. Add stage 1 around it, and prove each check with a planted fault.
3. Record the architecture before the second slice. Write the first behaviors
   and records from the first.
4. Add later stages when their need appears.

## Existing repository

1. Assess first. List each written rule as enforced, enforceable or judgment.
2. Turn on a check with today's violations as its baseline. Block new ones.
3. Remove the baseline in small changes. Do not mix it with feature work.
4. Find behavior before cleaning code. An odd branch may be a requirement.
5. Before removing anything, list what it does, who reads it and what replaces
   it. Read the thing itself, not a summary.

## CONSTRAINTS.md

Choose limits with `constraint-driven-development`. Keep them in one file. For each one, give the measure, the value, the command
that checks it and the reason.

```markdown
| Limit | Value | Checked by | Reason |
| --- | ---: | --- | --- |
| Production files | 138 | `make budgets` | Each file earns its place |
```

- Set limits from measurement.
- Change a limit in its own commit, with the reason.
- Lower a limit when the measured value drops.

## Where each check runs

| When | What | Aim |
| --- | --- | --- |
| Commit | Format and lint staged files, clones | Seconds |
| Push | The full local command | About a minute |
| Merge request | The same command, then browser, visual, contract and component benchmark checks | Minutes |
| Schedule | Full mutation run, macro benchmarks, live contracts, dependency review | Any |
| Deploy | Smoke test before traffic | Minutes |

A slow check gets skipped. Move it later before you remove it.

## Promote an advisory check

Write the condition when you add the check, such as 30 clean runs in a row.
Then make it block. An advisory check with no condition stays advisory.

## Port to another stack

1. Copy [stacks/_template.md](stacks/_template.md) and name it for the stack.
2. Fill each row from current official documentation and the repository.
3. Plant the fault in each row, and record the result.
4. Add lessons only after they happen.
