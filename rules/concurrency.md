---
id: concurrency
title: Concurrency — routines, tasks, and coordination
tier: 2
applyTo: "**/*.{go,rs,cs,py,ts,js,java,kt,dart,cpp,cc}"
skills: [plan-guard]
owner: repo-owner
---

Goroutines, coroutines, async tasks, virtual threads — the lightweight routine is the
same idea across languages, and so are the ways it goes wrong. Queueing behaviour is in
`scheduling.md`; memory visibility and races are in `memory-safety.md`. This pack is
about **lifetime, cancellation, and bounding**.

The three defects that account for most of it: a routine nobody waits for, a routine
nobody cancels, and an unbounded number of routines.

## Non-negotiable

1. **Every spawned routine has an owner that waits for it.** Fire-and-forget is a leak
   and a swallowed error.
   *Why:* an unawaited routine's exception vanishes, its work may outlive the request
   that needed it, and shutdown cannot know when it is safe to exit. Failures then
   present as missing work rather than as errors.
   *Check:* every spawn is inside a `WaitGroup`/`TaskGroup`/`errgroup`/`Task.WhenAll`,
   or explicitly detached with a comment saying who supervises it.

2. **Concurrency is bounded.** A worker pool, a semaphore, or a channel with capacity —
   never "one routine per item" over an unbounded collection.
   *Why:* routines are cheap but not free, and the resources they contend for —
   connections, file handles, memory, downstream capacity — are not cheap. Unbounded
   fan-out converts a large input into an outage in a dependency.

3. **Cancellation propagates.** A context, `CancellationToken`, `AbortSignal`, or
   equivalent is threaded through every call and actually checked.
   *Why:* without it, cancelling the caller leaves the work running — burning capacity
   for a result nobody will read, which is exactly when the system is already overloaded.
   *Check:* no function that can block takes no cancellation parameter.

4. **Never block the executor.** No synchronous I/O, no lock held across a suspension
   point, no CPU-bound loop on an async runtime or event loop.
   *Why:* async runtimes multiplex many tasks onto few threads. One blocking call
   removes a thread from the pool; enough of them deadlock everything, including the
   health check that would have told you.
   *Check:* blocking work goes to `spawn_blocking`, a dedicated pool, or a worker
   process.

5. **Shared mutable state is protected, and the lock order is documented.** Prefer not
   sharing at all — pass ownership or copies through channels.
   *Why:* a data race is undefined behaviour, not a rare wrong answer, and inconsistent
   lock order is a deadlock waiting for the right interleaving.

6. **Errors from concurrent work are collected and surfaced** — all of them, or the
   first with the rest logged. Never discarded.

## Prefer

7. **Structured concurrency**: routine lifetime bounded by a lexical scope, so nothing
   outlives the block that created it and cancellation propagates to children
   automatically. `errgroup` (Go), `TaskGroup` (Swift/Python), `JoinSet`/scoped tasks
   (Rust), structured task scope (Java), `CancellationTokenSource` chains (.NET).
   *Why:* it makes leaks a compile-or-scope-time property rather than a review question.

8. **Channels or queues to pass ownership** over shared memory with locks. Moving a
   value removes the need to synchronize access to it.

9. **Bounded channels** so a fast producer cannot outrun a slow consumer without
   pushback. An unbounded channel is an unbounded queue — `scheduling.md#2`.

10. **A deadline at the outermost caller, propagated down**, so total time is bounded
    rather than each hop having its own unrelated timeout.

11. **Immutable data shared freely**, mutable data owned by exactly one routine. Most
    synchronization disappears when the data cannot change.

12. **Atomics only for simple counters and flags.** Anything with an invariant across
    two fields needs a lock; lock-free algorithms are subtle enough that "we wrote our
    own" is almost always the wrong answer.

13. **Cooperative cancellation checks in long loops** — check the token each iteration
    or each batch, not only at the top.

14. **Deterministic tests for concurrent code**: an injected clock, a controllable
    scheduler, or a deterministic runtime. Where the language has a race detector, run
    it in CI (`-race`, TSan, `ThreadSanitizer`).

15. **Virtual threads / green threads for I/O-bound work** where the platform offers
    them — the code stays sequential and readable while scaling like async. Watch for
    pinning (a virtual thread blocked inside a native lock or `synchronized` block ties
    up its carrier).

## Avoid

16. **Spawning per item in a loop over unbounded input.** Batch it and bound it.

17. **`async` functions that are never awaited**, and `Task`/`Promise` results dropped.
    Both hide exceptions.

18. **Holding a lock across `await`, `yield`, or any suspension.** The continuation may
    resume on another thread, and the lock may not be re-entrant or may deadlock with
    the runtime.

19. **`sleep` as synchronization.** Poll a condition with a timeout, or use the
    primitive that exists — condition variable, channel, completion signal.

20. **Sharing a non-thread-safe client across routines** — a channel, a DB connection, a
    cursor, an HTTP client with mutable state. Pool them or give each routine its own.

21. **Catching and swallowing cancellation as an error.** Cancellation is a normal
    control-flow signal; log it as such and propagate it.

22. **`Thread.Sleep` or busy-waiting inside a routine on a shared pool.** It occupies a
    slot that other work needs, and the pool's sizing assumed it would not.

23. **Assuming completion order matches submission order.** With N workers, results
    arrive in arbitrary order — if order matters, partition by key and use one consumer
    per key.

**Reference:** `rules/references/concurrency.md` — the primitives mapped across
languages, structured-concurrency idioms with code, bounding patterns, cancellation
propagation, blocking-the-executor detection, and a diagnosis table.
Load it when implementing; the rules above stand on their own.
