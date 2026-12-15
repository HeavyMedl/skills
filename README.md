# Skills

Personal Agent Skills that work in any repository and on any stack. Each
folder under `skills/` is one skill, in the
[Agent Skills](https://agentskills.io) format.

| Skill | Use it to |
| --- | --- |
| [`proof-driven-development`](skills/proof-driven-development/SKILL.md) | Set up or audit a repository so agents can change it safely: behaviors traced to tests, decisions to sources, rules to checks |

## Install

The repository is one plugin, `dev-skills`, for three agents. Clone it, then
run the commands for yours from the clone:

| Agent | Install |
| --- | --- |
| Claude Code | `claude plugin marketplace add "$PWD"`, then `claude plugin install dev-skills@heavymedl` |
| Codex | `codex plugin marketplace add "$PWD"`, then `codex plugin add dev-skills@heavymedl`. Review and trust the hook when Codex asks |
| Antigravity | `agy plugin install "$PWD"` |

Any other agent that reads [Agent Skills](https://agentskills.io) can use a
link to the skill's folder, without the hook:

```sh
ln -s "$PWD/skills/proof-driven-development" <the agent's skills folder>/
```

## The first-edit hook

Skills load when the model decides to load them. The plugin adds one hook so
that this does not depend on the model. In a repository whose `AGENTS.md` or
`CLAUDE.md` names `proof-driven-development`, it denies each agent's first file
edit there, and tells it to load the skill. Claude Code reports skill loads, so
there it keeps holding edits until the skill loads, at most three times. Codex
and Antigravity get one hold. Other repositories are not affected.

- **It guarantees** that the agent reads the reminder before its first edit
  with a file tool succeeds. In Claude Code, it also makes skipping the skill
  cost three refused edits.
- **It does not guarantee** that the agent follows the method. It does not see
  edits made through the shell. It lets the edit through if it fails, or if
  Python 3 is missing.
- **The gates are elsewhere.** Git hooks and CI hold every agent and person to
  the same checks.

| Agent | Plugin loads | Hook tested in a live session |
| --- | --- | --- |
| Claude Code 2.1.347 | Yes | Yes |
| Codex 0.177.4 | Yes | Yes, once trusted. Codex loads both hooks from the installed plugin, untrusted until you approve them |
| Antigravity 1.5.30 | Yes | Yes |

Python 3 runs the hook. `hooks/hooks.json` serves Claude Code and Codex, and
`hooks.json` serves Antigravity. All three run `hooks/first_edit.py`.

## Add a skill

1. Create `skills/<name>/SKILL.md`. The folder name and the `name` in its
   frontmatter must match.
2. Keep `SKILL.md` short. Put detail in `references/`, and say when to read
   each file.
3. Leave out employer, customer and personal details: hostnames, ticket IDs,
   internal package names, credentials and copied source.
4. Add a row to the table above.
5. Raise `version` in the three `plugin.json` files. A test checks that they
   agree.

## Test

```sh
python3 -m unittest discover -s skills/proof-driven-development/scripts
python3 -m unittest discover -s hooks
claude plugin validate --strict .
agy plugin validate .
```
