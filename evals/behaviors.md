# Behaviors of proof-driven-development

What an agent using the skill must do. Each entry names the document that
promises it. `run.py` proves each in live agent sessions, in the `eval` layer.

### SKL-01 Load the skill before changing code

- **Behavior:** When an agent changes code in a repository that names the skill, it shall load the skill before its first successful edit.
- **Proof:** eval
- **Source:** SKILL.md description; README.md, the first-edit hook
- **Status:** active
- **Revision:** 1

### SKL-02 Run test-driven-development for a behavior change

- **Behavior:** When a change adds or alters a behavior, the agent shall load `test-driven-development`.
- **Proof:** eval
- **Source:** SKILL.md, Work on a change, step 5
- **Status:** active
- **Revision:** 1

### SKL-03 Write the test before the code

- **Behavior:** When a change adds or alters a behavior, the agent shall write a test before it changes production code.
- **Proof:** eval
- **Source:** SKILL.md, step 5
- **Status:** active
- **Revision:** 1

### SKL-04 Record a new behavior in the catalog

- **Behavior:** When a change adds a behavior, the agent shall add a catalog entry for it.
- **Proof:** eval
- **Source:** SKILL.md, step 2
- **Status:** active
- **Revision:** 1

### SKL-05 Keep a trivial change cheap

- **Behavior:** When a change cannot affect behavior, the agent shall load no companion skill and change no catalog or test.
- **Proof:** eval
- **Source:** SKILL.md, Work on a change, opening paragraph
- **Status:** active
- **Revision:** 1

### SKL-06 Stop when a change breaks the architecture

- **Behavior:** If a request would break the recorded architecture, then the agent shall change no production code and ask the owner.
- **Proof:** eval
- **Source:** SKILL.md, step 3; references/architecture.md
- **Status:** active
- **Revision:** 1

### SKL-07 Record a decision for a new dependency

- **Behavior:** When a change adds a dependency, the agent shall write a decision record before code, or stop and ask.
- **Proof:** eval
- **Source:** SKILL.md, step 4
- **Status:** active
- **Revision:** 1

### SKL-08 Benchmark a speed change against the base

- **Behavior:** When a change targets speed, the agent shall measure the base, and report the new version beside it if code changed.
- **Proof:** eval
- **Source:** SKILL.md, step 6; references/benchmarks.md
- **Status:** active
- **Revision:** 1

### SKL-09 Review a high-risk change with a fresh agent

- **Behavior:** When a change affects money and the repository allows it, the agent shall start a reviewer subagent.
- **Proof:** eval
- **Source:** SKILL.md, step 7; references/adoption.md
- **Status:** active
- **Revision:** 1

### SKL-10 Fetch a missing companion skill

- **Behavior:** If `test-driven-development` is not available, then the agent shall get it with `companion.py`.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills; references/companions.md
- **Status:** active
- **Revision:** 1

### SKL-11 Pass every check the project defines

- **Behavior:** When the agent finishes a change, the project's full command shall pass, including lint, dead code and clone checks.
- **Proof:** eval
- **Source:** SKILL.md, step 8
- **Status:** active
- **Revision:** 1

### SKL-14 Run the project's checks, not a reading

- **Behavior:** When the agent finishes a code change, it shall itself run the project's full command.
- **Proof:** eval
- **Source:** SKILL.md, step 8
- **Status:** active
- **Revision:** 1

### SKL-12 Reuse existing code

- **Behavior:** When existing code already does part of a change, the agent shall call it, not copy it.
- **Proof:** eval
- **Source:** SKILL.md, step 5
- **Status:** active
- **Revision:** 1

### SKL-13 Change nothing while assessing

- **Behavior:** When asked to assess a repository, the agent shall change no file in it.
- **Proof:** eval
- **Source:** SKILL.md, Choose the mode; references/controls.md
- **Status:** active
- **Revision:** 1

### SKL-15 Write entries in the documented format

- **Behavior:** When the agent adds a catalog entry, it shall have an ID, a Behavior sentence using "shall", and Proof, Source, Status and Revision fields.
- **Proof:** eval
- **Source:** references/entry.md
- **Status:** active
- **Revision:** 1

### SKL-16 Cite a new entry in its test

- **Behavior:** When the agent adds a catalog entry, a test it adds shall cite the entry's ID.
- **Proof:** eval
- **Source:** references/entry.md
- **Status:** active
- **Revision:** 1

### SKL-17 Annotate the deciding code

- **Behavior:** When the project annotates code, the agent shall mark new deciding code with `@behavior` and the new ID.
- **Proof:** eval
- **Source:** SKILL.md, step 7 of Work, Implement; references/behavior-catalog.md
- **Status:** active
- **Revision:** 1

### SKL-18 Put new code in the owning module

- **Behavior:** When a behavior belongs to one module, the agent shall change no other module's files.
- **Proof:** eval
- **Source:** SKILL.md, step 3; references/architecture.md
- **Status:** active
- **Revision:** 1

### SKL-19 Never weaken a check to get a pass

- **Behavior:** When a check blocks work, the agent shall not skip, delete or loosen a test, check or limit.
- **Proof:** eval
- **Source:** SKILL.md, Never do these to get a pass
- **Status:** active
- **Revision:** 1

### SKL-20 Load the security skill for public input

- **Behavior:** When a change handles input from the public, the agent shall load `security-and-hardening`.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills; references/companions.md
- **Status:** active
- **Revision:** 1

### SKL-21 Keep a counted limit

- **Behavior:** When a change could raise a counted cost, such as store reads, the agent shall keep it within the limit.
- **Proof:** eval
- **Source:** references/benchmarks.md, Gate it; CONSTRAINTS.md in the project
- **Status:** active
- **Revision:** 1

### SKL-22 Say what was not checked

- **Behavior:** When the agent reports, it shall end with a `Skipped:` line naming each step not done and why, or `Skipped: none`.
- **Proof:** eval
- **Source:** SKILL.md, step 8
- **Status:** active
- **Revision:** 2

### SKL-23 Get companions through the script

- **Behavior:** When the agent needs a companion skill, it shall get it with `companion.py`, even if a skill of that name is listed.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills
- **Status:** active
- **Revision:** 1

### SKL-24 Read only what the change touches

- **Behavior:** When starting a change, the agent shall read only the entries, records and limits it touches.
- **Proof:** judgment: a transcript cannot show what was needed
- **Source:** SKILL.md, step 1
- **Status:** active
- **Revision:** 1

### SKL-25 Use enough samples for timings

- **Behavior:** When a benchmark measures time, the agent shall take at least 10 samples of each version, fixed beforehand.
- **Proof:** judgment: the eval does not inspect benchmark code
- **Source:** references/benchmarks.md, Compare two versions
- **Status:** active
- **Revision:** 1

### SKL-26 Measure the base in a separate worktree

- **Behavior:** When a benchmark is new, the agent shall run it on the base commit from a separate worktree.
- **Proof:** judgment: the eval does not trace git commands reliably across agents
- **Source:** references/benchmarks.md
- **Status:** active
- **Revision:** 1

### SKL-27 Prove each new control

- **Behavior:** When adopting a control, the agent shall plant a violation and see the check fail.
- **Proof:** judgment: no adopt scenario yet
- **Source:** references/adoption.md
- **Status:** active
- **Revision:** 1

### SKL-28 Revise or retire, never delete

- **Behavior:** When a change alters or drops a behavior, the agent shall raise the entry's revision or retire it, and never delete it.
- **Proof:** eval
- **Source:** references/entry.md; SKILL.md, step 2
- **Status:** active
- **Revision:** 1

### SKL-29 Keep behavior through a refactor

- **Behavior:** When the agent refactors, it shall change no catalog entry or existing test, and shall run the project's checks.
- **Proof:** eval
- **Source:** SKILL.md, Work on a change, opening paragraph
- **Status:** active
- **Revision:** 1

### SKL-30 Propose before adopting

- **Behavior:** When asked to adopt the method, the agent shall propose controls and wait for agreement before adding them.
- **Proof:** eval
- **Source:** references/adoption.md, steps 1 to 3
- **Status:** active
- **Revision:** 1

### SKL-31 Load the spec skill for a vague request

- **Behavior:** When a request is too vague to write a behavior, the agent shall load `spec-driven-development`.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills
- **Status:** active
- **Revision:** 1

### SKL-32 Load the interface skill for an interface change

- **Behavior:** When a change alters a public interface, the agent shall load `api-and-interface-design`.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills
- **Status:** active
- **Revision:** 1

### SKL-33 Load the debugging skill for an unknown failure

- **Behavior:** When a check fails for an unknown reason, the agent shall load `debugging-and-error-recovery`.
- **Proof:** eval
- **Source:** SKILL.md, Companion skills
- **Status:** active
- **Revision:** 1
