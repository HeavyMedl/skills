# Principles

These hold on any stack. They name no tools.

## Evidence

1. **Decide from evidence.** A decision cites a primary source for the
   practice, and a real need in this project. Missing either one, do not add
   the thing.
2. **Research, record, then build.** A short record before the code is
   cheaper than explaining the code later.
3. **Prove the check.** A check that has never failed may not work. Plant the
   fault it exists to catch.
4. **Measure before limiting.** Start from today's value, then tighten. An
   invented target gets ignored.
5. **Say what is unknown.** Separate verified, inferred and skipped.

## Rules

6. **Make a checkable rule a check.** Keep prose for judgment. Where a check
   exists, point to it and do not restate it.
7. **Block or remove.** Warnings accumulate until nobody reads them. A new or
   unstable check may be advisory, with a written condition for blocking.
8. **Give one command to everyone.** People, agents, hooks and CI get the same
   answer from the same command.
9. **Make failures instructive.** Name the file, the rule and the fix. For an
   agent, the failure message is the documentation.
10. **Protect the gates.** Loosening a limit is a separate, explained change.

## Code

11. **Add nothing by default.** Prefer, in order: no code, a platform or
    framework feature, an existing dependency, then new code.
12. **Earn each boundary.** A file or layer must separate runtimes, isolate an
    outside contract, give a test a seam, or hide real complexity. Ask what
    breaks if it merges into its caller. A boundary the chosen architecture
    defines has already earned its place. Change it only by a decision record.
13. **Prefer some duplication to the wrong abstraction.** Extract when the
    copies share one meaning, not only the same shape.
14. **Give each fact one home.** This covers types, configuration, fixtures,
    terms and docs. Link to it from everywhere else.

## Tests

15. **Test behavior, not mechanism.** A simpler design with the same
    observable result should pass the same tests.
16. **Use the lowest layer that proves it.** Go higher only for what a lower
    layer cannot show.
17. **Keep outside systems out of blocking tests.** Fake them at the network
    edge. Check the live contract in a separate job.
18. **Do not let degraded look healthy.** A test that passes on a cached or
    fallback result proves the fallback, not the feature.
19. **Fix flaky tests.** A pass on retry is a failure with a delay.

## Speed

20. **Measure, then optimize.** Compare with the previous version on the same
    machine, and know the noise. Block on counts. Report time.

## Review

21. **Do not grade your own work.** A fresh reviewer gets the change and the
    contract, not the author's argument.
22. **Check the reviewer too.** Confirm each finding in the source.
23. **Keep reviews small enough to read.** Split a large diff into parts, then
    review how the parts meet.
