# Resource use and cleanup

Read before starting a build, test, capture, local service or other task
that creates files or processes. These are operating instructions. They do
not install a monitor or a cleanup hook.

## Before work

- Identify existing edits, output directories, running services, open ports
  and shared caches. Note available disk space and memory before heavy jobs.
  Record the baseline and who owns each process that might need to stop.
- Use the project's ignored build directory for reusable outputs and one
  unique scratch directory for this run. Keep recordings, traces and logs
  there until you know which are needed. Write durable measurements into
  the project report. Keep requested deliverables where readers can find them.
- Arrange teardown before starting the first worker. Use a scoped runner or
  a cleanup handler that also runs on failure. Track process handles, child
  jobs and disposable paths. Keep enough information to resume cleanup after
  a hard stop. Avoid concurrent builds that write the same outputs.

## While working

- Watch process memory, system pressure and free disk during heavy or
  long-running work. Bound concurrency, log size, retries and recording time.
  Reduce load if the host starts paging or runs short of space.
- For allocation, lifecycle or persistent work changes, use
  [benchmarks.md](benchmarks.md). Repeat the same workload before and after.
  Include startup, warm-up, repeated use, return to idle and teardown.
  Capture peak and settled resident memory and relevant live counts, such as
  open handles, resources, tasks or objects. Note the sampling interval and
  which processes, heaps and devices the measurement covers.
- Investigate growth across equivalent settled samples. Use the stack's
  leak detector or profiler when available. Separate caches and allocator
  retention from live objects. A flat sample or clean exit alone cannot prove
  there are no leaks. Record missing coverage and unresolved growth.

## Before handoff

- Shut down test servers, emulators, daemons, watchers and workers started
  for this run unless the user wants them running. Request a graceful exit,
  wait, collect the exit status and check for surviving children or listeners.
  Confirm ownership again before escalating. Leave pre-existing or shared
  services alone. Never kill by name alone.
- Remove only identified disposable outputs. Preserve user edits, reusable
  dependencies, prior deliverables and evidence needed for unresolved failures.
  Never use a blanket clean to remove unknown files.
- Compare the final process list, workspace changes, disk and memory with
  the baseline. Report measurements, limitations, retained outputs and any
  cleanup that could not be confirmed. Repeat after an interrupted run.
