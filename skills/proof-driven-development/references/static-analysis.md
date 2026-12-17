# Static analysis across stacks

Use this checklist during assessment, adoption and changes to build or lint
configuration. Preserve the purpose of each check when the stack changes.
Record any missing capability and its impact. Use the agreed adoption stage.

## Stage 1 and above

1. Inventory production, tests, build tools, content scripts and generated
   outputs. Identify entry points, runtime registration and exclusions.
   Inspect the effective configuration on a real file in each scope.
2. Require separate evidence for formatting, lint and type safety. Identify
   resolved presets, plugins, enabled rule names, severities, overrides and
   the warning policy. Include framework rules, unsafe operations, ignored
   results, unused locals and confusing nested conditionals where supported.
   Require public API documentation checks, parameter and return validation,
   import grouping and safe declaration ordering where supported. Identify constructs
   whose order changes behavior or binary layout. Preserve those orders.
   Probe missing docs, a stale parameter, a missing return and unsorted imports.
3. Check the actual command and its exit status. Record local diagnostics,
   uploaded reports, server quality profiles and required checks separately.
   An installed plugin or scanner is insufficient evidence of enforcement.

## Stage 3 and above

- Gate **cyclomatic complexity** (independent control paths) and **cognitive
  complexity** (difficulty following flow, including nesting) per function
  where supported. Measure both. File length and nesting depth alone cannot
  establish either score. Record analyzer versions, variants, treatment of
  macros and thresholds. Compare a flat series of decisions with a deeply
  nested function. Confirm each gate can fail independently.
- Check dead code beyond unused locals. Look for unused functions, exports,
  unreachable files, unreferenced resources, unused dependencies and missing
  declarations. Run both production and whole-project analysis. Plant an
  export used only by tests. Explain dynamic entry points individually.
  Report gaps per category, including when a stack lacks a reliable tool.
- Enforce clone detection, size limits, dependency approval and module
  boundaries separately. Probe cross-file copies and forbidden imports.
  Check that new files enter the build and scans. Detect empty inputs.
  Test [dependency direction and cycles](fitness.md#make-the-boundary-testable)
  independently. Record which edges and languages the analyzer can see.
- Start with measured values. Refactor outliers or record narrow exceptions
  with reasons and removal conditions. Reject new debt and stale exceptions.
  Keep threshold changes reviewable. Never raise a limit to pass a change.

## Optional semantic clone review

During adoption, offer similarity analysis alongside the existing clone
check. Ask before installing a model or enabling inference. Record the
decision. See [one local example](stacks/cpp-godot.md#semantic-clone-example).

- Check language coverage, model license, download size and where source,
  embeddings and logs go. Prefer local inference. Require separate approval
  before sending code off the machine. Keep credentials out of local calls.
- Start advisory at review or after required pre-push checks. Scan the
  outgoing revision. Show file pairs and scores. Report unavailable or
  empty scans separately from zero findings. Preserve required exit codes.
- Plant an equivalent rewrite and a distinct pair with similar names.
  Inspect matches by hand. Record false positives and misses, cold and warm
  cost, timeouts and worker cleanup. Test with the provider offline.
- Keep deterministic checks in place. A score cannot prove equivalence.
  Consider blocking only after calibration and explicit owner approval.

## Proof

For each applicable row in the [verification table](controls.md#verification-table)
record the scope, command, effective rule, limit, baseline and enforcement
point. Save the expected diagnostic from a disposable fault and the passing
rerun. A tool that silently skips the fixture leaves that scope unproven.
Link the chosen tools' documentation from the stack recipe. Review gaps
before claiming a stage complete.
