# Behavior catalog

A catalog lists what the system must do, as results someone outside the code
can observe. Each entry has a permanent ID. Tests cite the ID, so anyone can
ask "what proves this?" and "why does this test exist?".

It combines established practices: ISO/IEC/IEEE 29148 requirement qualities,
EARS sentence patterns, and two-way traceability as NASA and ISTQB describe
it. Sources and limits are in [evidence.md](evidence.md). It is a lightweight
method, not a claim of compliance with any standard.

Write and cite entries as [entry.md](entry.md) says. This file covers
tracing, code annotations, building a catalog and keeping it true.

## Trace both ways

| Direction | Question | Fault it finds |
| --- | --- | --- |
| Behavior to test | Is each active behavior proven in each declared layer? | Missing proof |
| Test to behavior | Does each citation name an active behavior? | Orphaned or retired citation |
| Code to behavior | Does each annotation name an active behavior? | Code kept for a retired behavior |
| Behavior to module | Does one module own it, and does its code sit there? | A slice in the wrong place |
| Revision | Does the citation match the current meaning? | Stale proof |

### Annotate the code

Mark the code that decides a behavior with `@behavior` and its IDs, in the
language's own comment:

```text
// @behavior CTX-02 CTX-03@2
```

- Put it at the decision, not on every function the request passes through.
- In a format without comments, use a field that tools ignore, such as a `"//"`
  key in JSON.
- Add words after the IDs only for a reason the code cannot show.
- Use it in code only. A test cites the ID in its name, so that the test
  report carries it.

No standard defines this syntax across languages. Our sources ask
for the trace, not for a notation. Tools each define their own: Doxygen
has `\satisfies` and `\verifies`, StrictDoc has `@relation(...)`, and
OpenFastTrace has `[impl->...]`. If the project uses one of those, keep its
syntax. Otherwise `@behavior` reads the same in any language. It also beats a
bare ID in a comment, because a tool can tell a claim from a mention. Declare
it as a known tag if a documentation linter objects.

Annotations are optional. Require one for each entry when outside consumers
depend on the behavior, as with a shared library. Elsewhere, check only the
ones that exist.

### Run the check

```sh
python3 <skill>/scripts/trace_behaviors.py docs/behavior-catalog.md \
  --junit unit=reports/unit.xml --junit system=reports/system.xml \
  --code 'src/**/*.py' --module 'orders=src/orders/**/*'
```

It needs Python 3.9 or later. It fails on missing proof in a declared layer, an
unknown ID in a known area, a retired ID, an outdated revision, code outside its module, and a
malformed entry. Use `--junit` in CI: it counts only tests that ran and passed.
`--tests unit='tests/**/*.py'` is a quick look that counts any mention, even in
a comment. Have the test runner produce a fresh report for each layer.
The tracer rejects a report path reused across layers, including overlapping
globs. It cannot detect copied reports or infer which layer a test exercises.
Check the runner filters. `--require-code` needs an annotation for each active entry. Copy the
script into the project, so CI does not depend on this skill.

### What a trace cannot show

A citation shows that a test claims to prove something. It does not show that
the assertion is right. Review the assertion, and use mutation testing to find
weak ones.

## Build one for an existing system

1. Gather sources: docs, tests, public interfaces, monitors, incidents and
   support issues. Read code last, since it shows mechanism and bugs alike.
2. Draft entries by area. Mark each `proposed`.
3. For unclear behavior, write a characterization test that records what the
   system does today. This shows current behavior, not correct behavior.
4. Have an owner accept, correct or retire each entry. An agent never decides
   alone that an observed behavior is required.
5. Trace existing tests. Set the number of unproven entries as the limit with
   `--max-unproven`, then lower it.

Start with behaviors that would hurt most if lost. A small true catalog is
better than a complete stale one.

## Keep behavior through a rewrite

1. Finish the catalog before designing the replacement.
2. Record the old system's outputs on fixed inputs, including failures.
3. Compare the new system with the same checks. Run the old system against
   itself first, to find noise.
4. Plant a difference and confirm that the comparison fails.
5. Classify each difference: a defect, or a change with a decision record.
6. Give each entry a permanent test, then delete the comparison tools.

Match outcomes, not mechanisms. A simpler design with the same result passes.

## Keep it true

- Change the entry in the same commit as the behavior.
- Retire an entry, and never delete it. The ID stays taken.
- A bug fix either had a missing entry, a missing test or a weak assertion.
  Fix that too.
- Review the catalog when the product's purpose changes, not on a calendar.
