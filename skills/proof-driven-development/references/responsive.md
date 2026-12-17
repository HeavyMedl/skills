# Responsive validation

Use this guide for work that affects graphical layout, rendering or input.
Choose checks that could reveal the specific failure. Record selection and
limits with the behavior and link the evidence in the project report.

## Pick a small matrix

- Start with the narrowest usable view, a typical view and a wider view.
  Add a case only for a distinct risk, such as a layout boundary, an
  obstruction, large type or a change in pixel density. Reuse existing
  launch commands and parameterize the cases.
- Distinguish logical layout units from output pixels. Record the requested
  and observed viewport, scale, orientation and usable bounds. If a host
  overrides the size or an inset never appears, fail that case as untested.
- Use a fast local preview while editing. For platform behavior, run the
  built artifact on the target runtime or its simulator. Reserve physical
  reach, touch latency, power and heat claims for hardware measurements.

## Capture and challenge

1. Pin the build, renderer, inputs, data and timing needed to replay the
   case. Exercise relevant themes, long content and accessibility settings.
   Capture the start, a meaningful intermediate state and the result.
2. Send input through the real dispatch path. Check a known outcome using
   independent landmarks or expected state. Try an edge target and resize
   during interaction when supported. A screenshot alone cannot prove a hit.
3. Keep full resolution captures. Generate a labeled contact sheet for
   comparison. Review text, clipping, contrast and occlusion at full size.
   Check transient effects with controlled timing or a recording.
4. Compare deterministic states with reviewed references. Document any
   tolerance and demonstrate it catches a planted defect. Require every
   expected case. Keep failed candidates separate and never replace a
   reference automatically. Show changes to the reviewer before promotion.
5. For idle work and memory, follow [benchmarks](benchmarks.md). Check
   process identity, sample continuity and a positive sign of activity
   before accepting a quiet interval. Report noise and limits separately
   from visual results.

Use [operations](operations.md) for isolation and cleanup. Invalidate stale
reports before starting. Publish the observed cases, failures and omissions
even when a run stops early. Keep host settings and user sessions intact.
