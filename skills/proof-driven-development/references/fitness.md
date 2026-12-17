# Architecture checks

## Before extending a component

Review the affected part of the map when a change adds a responsibility,
a dependency, shared mutable state, a timer, a callback or work that
outlives its caller. Put brief answers in the existing plan or review.

1. Who owns the decision and the state? Which direction may dependencies
   run? Can an existing facility do this within the agreed boundary?
2. Who starts, cancels and releases the work? What else may run at the
   same time? For independent lifetimes, use the overlap test below.
3. What concrete mistake would break the design? Name a check that would
   detect it. If only review can tell, say what evidence to inspect.

A new collaborator is a reason to inspect ownership. Split a component
when separate responsibilities need to change independently and the split
solves a demonstrated problem. Avoid arbitrary limits on collaborator
counts. A small function can still call the wrong module.

## Make the boundary testable

Check dependency direction and cycles separately where the architecture
requires them. An allowed module can still complete a forbidden cycle.
Specify what counts as an edge, which sources are scanned and how new
or missing modules are detected. Prefer the stack's dependency analyzer.
A source scan can miss generated links, aliases and runtime registration.

Plant a forbidden dependency without a cycle and a cycle of otherwise
allowed edges. Include a passing case with a shared dependency. Verify
the actual gate fails for the intended reason and shows the offending
path. For a staged gate, change only the staged copy in a disposable
checkout or index. Keep structural checks fast and exercise behavior
through the full verification path.

[ArchUnit's guide](https://www.archunit.org/userguide/html/000_Index.html)
illustrates separate layer and cycle checks on compiled classes. It does
not establish the right boundaries for a project or prove event ordering.

## When work overlaps

Import checks cannot tell whether starting one operation silently ends
another. Trace a real overlap before adding machinery. Name the owner of the
state, time and resources. Record what should happen to the first operation
on another start, cancellation and owner shutdown. It may finish, pause,
settle immediately or be replaced. Say which results must still be delivered
once and which late callbacks must be ignored. Use existing lifecycle and
scheduling facilities where they express that policy.

Test the policy through observable outcomes. Run A alone, then start B
partway through A. Compare at equal elapsed times. For example, replacing
a search should discard its late results. Hiding its progress indicator
should leave the search running unless hiding explicitly cancels it.
Try one step across a deadline and several smaller steps. Compare just
before, at and after the deadline. If a callback can cancel or replace
work during completion, trigger it there and check for stale delivery.
Check the final state, delivery count and return to idle. Prove the test catches a fault
such as resetting A's deadline when B starts.

For repeated starts, measure peak live work and retained resources after
drain. A timeout alone gives no count bound without a bound on arrivals.
Check what happens at capacity before introducing a pool or queue.
See [operations](operations.md) for measurement and cleanup.
