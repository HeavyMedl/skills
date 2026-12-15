# Agent guide

A collection of Agent Skills, published as one plugin for several coding
agents. [README.md](README.md) covers install, the hook and adding a skill.

## Check a change

Run every command under "Test" in the README. All of them must pass.

## Rules

- Keep skills free of any one agent, language or employer. Details of one agent
  belong in its plugin manifest or hook file. Details of one stack belong in a
  skill's `references/stacks/`.
- Never add hostnames, ticket IDs, internal package names, credentials,
  personal details or source copied from a private project.
- Keep `SKILL.md` under 200 lines. Put detail in `references/`, and say when to
  read each file.
- State only what a source or a test supports. Link the source, and say what it
  does not show.
- Scripts use the Python standard library only, and run on Python 3.9.
- Each rule a script or hook enforces has a test that plants the fault.
- A hook fails open. It must never stop work because of its own error.
- Write plain, short sentences. Do not use em or en dashes as punctuation.
