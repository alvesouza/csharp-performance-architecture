# concurrency — reference

Loaded on demand from `rules/concurrency.md`. Rules live there; this is the detail
needed to implement them.

## 1. The primitives, mapped

| Concept | Go | Rust | C#/.NET | Python | Java | TypeScript |
|---|---|---|---|---|---|---|
| Routine | goroutine | `tokio::spawn` | `Task` | `asyncio.Task` | virtual thread | `Promise` |
| Scoped group | `errgroup.Group` | `JoinSet` / scoped | `Task.WhenAll` | `TaskGroup` | `StructuredTaskScope` | `Promise.all` |
| Cancellation | `context.Context` | `CancellationToken` | `CancellationToken` | `Task.cancel()` | interrupt / scope | `AbortSignal` |
| Channel | `chan T` | `mpsc`, `broadcast` | `Channel<T>` | `asyncio.Queue` | `BlockingQueue` | async iterator |
| Bounding | buffered chan, sem | `Semaphore` | `SemaphoreSlim` | `Semaphore` | `Semaphore` | `p-limit` |
| Blocking escape | (threads are real) | `spawn_blocking` | `Task.Run` | `run_in_executor` | (virtual threads) | `worker_threads` |
| Race detector | `-race` | Miri / loom | — | — | — | — |

## 2. Structured concurrency

The shape: children cannot outlive the scope, and cancelling the scope cancels them.

```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(10)                                   // bounded — rule 2
for _, id := range ids {
    id := id
    g.Go(func() error {
        return process(ctx, id)                  // ctx cancelled if any sibling fails
    })
}
if err := g.Wait(); err != nil {                 // owner waits — rule 1
    return err
}
```

```python
async with asyncio.TaskGroup() as tg:            # 3.11+
    for id in ids:
        tg.create_task(process(id))
# Exiting the block waits for all; a failure cancels the siblings and raises a group.
```

```rust
let mut set = JoinSet::new();
let sem = Arc::new(Semaphore::new(10));
for id in ids {
    let permit = sem.clone().acquire_owned().await?;
    set.spawn(async move { let _p = permit; process(id).await });
}
while let Some(res) = set.join_next().await { res??; }
```

```csharp
using var cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
await Parallel.ForEachAsync(
    ids,
    new ParallelOptions { MaxDegreeOfParallelism = 10, CancellationToken = cts.Token },
    async (id, token) => await ProcessAsync(id, token));
```

Every one of these has the three properties: bounded, awaited, cancellable.

## 3. Bounding patterns

| Pattern | Use |
|---|---|
| **Semaphore** | Cap concurrent access to a resource, keep the code shape |
| **Worker pool + queue** | Steady throughput, fixed resource footprint |
| **Bounded channel** | Producer/consumer with natural backpressure |
| **Batching** | Amortize per-item overhead — size *and* time bound |

```go
// Worker pool: N workers, bounded queue, clean shutdown
jobs := make(chan Job, 100)          // bounded: producer blocks when full
var wg sync.WaitGroup
for i := 0; i < 8; i++ {
    wg.Add(1)
    go func() { defer wg.Done(); for j := range jobs { handle(ctx, j) } }()
}
for _, j := range work { 
    select {
    case jobs <- j:
    case <-ctx.Done(): break         // do not block forever on shutdown
    }
}
close(jobs)                          // signals workers to drain and exit
wg.Wait()
```

Sizing: **CPU-bound** ≈ core count; **I/O-bound** ≈ concurrency the downstream can take,
which is usually the connection-pool size, not the core count. Deriving an I/O pool size
from `ProcessorCount` is a common and invisible mistake — and it should be config, per
`local-dev.md#1`.

## 4. Cancellation

```go
func process(ctx context.Context, items []Item) error {
    for i, item := range items {
        if i%100 == 0 {                       // check periodically in long loops
            if err := ctx.Err(); err != nil { return err }
        }
        if err := doWork(ctx, item); err != nil { return err }   // propagate ctx
    }
    return nil
}
```

Rules:

- Accept cancellation as a **parameter**, never read it from a global.
- Pass it to every call that can block. A function that takes no token cannot be
  cancelled, and neither can anything it calls.
- Check it in long loops, per iteration or per batch.
- **Cancellation is not an error.** Distinguish `Canceled` from a failure in logs,
  metrics, and retry logic — retrying a cancelled operation is wrong.
- Always release the cancellation source (`defer cancel()`); a linked token source that
  is never disposed is a leak.

## 5. Blocking the executor

The failure that takes down async services. Symptoms: latency climbs across *unrelated*
endpoints, the thread pool grows, health checks time out, and CPU is low.

| Runtime | Blocking looks like | Escape |
|---|---|---|
| Node | Sync `fs`, big `JSON.parse`, crypto, `zlib` sync | `worker_threads`, async APIs |
| Python asyncio | `requests`, `time.sleep`, blocking DB driver | `run_in_executor`, async drivers |
| Tokio | Sync I/O, `std::thread::sleep`, long CPU loop | `spawn_blocking` |
| .NET | `.Result`, `.Wait()`, sync-over-async | Async all the way |
| Java virtual threads | `synchronized` block over I/O, native calls | `ReentrantLock` instead of `synchronized` |

Java's case is specific and easy to miss: a virtual thread blocking inside a
`synchronized` block **pins** its carrier thread, removing it from the pool. Use
`ReentrantLock`, which the runtime can unmount.

Detect it: `.Result`/`.Wait()` by grep; blocking calls inside async functions by lint;
event-loop lag as a metric; thread-pool starvation counters.

## 6. Channels

```go
ch := make(chan T)        // unbuffered: rendezvous, sender waits for receiver
ch := make(chan T, 100)   // buffered: sender proceeds until full — backpressure at 100
```

- **Only the sender closes**, and only once. Closing from the receiver, or twice, panics.
- Receiving from a closed channel yields the zero value immediately — use the
  two-value form to distinguish.
- `select` with a `default` is non-blocking; without one it blocks until a case is ready.
- Always include a cancellation case in a `select` that could block indefinitely.
- An unbuffered channel is a synchronization point, not just a pipe.

Fan-in of results while preserving cancellation:

```go
results := make(chan Result, len(ids))
// ... workers write to results ...
for i := 0; i < len(ids); i++ {
    select {
    case r := <-results: collect(r)
    case <-ctx.Done():   return ctx.Err()
    }
}
```

## 7. Testing

- Run the race detector in CI — `go test -race`, TSan for C/C++/Rust. It finds real
  races that no amount of review will.
- **Inject the clock.** Any test that depends on wall time is flaky by construction —
  `testing/synctest`, `tokio::time::pause`, `FakeTimeProvider`, `freezegun`.
- Test cancellation explicitly: cancel mid-flight and assert the work stopped and
  resources were released.
- Test the bound: submit more than the limit and assert concurrency never exceeded it.
- Stress with a shuffled scheduler or many iterations; a race that appears once in a
  thousand runs is still a race.
- Property-test idempotency and commutativity of concurrent operations.

## 8. Diagnosis

| Symptom | Likely cause |
|---|---|
| Memory grows steadily, routine count climbs | Leaked routines — nobody awaits, or a channel never closed |
| Unrelated endpoints slow together, low CPU | Blocking the executor |
| Deadlock under load only | Inconsistent lock order, or pool exhausted by nested acquisition |
| Work continues after the client disconnected | Cancellation not propagated |
| Downstream service overwhelmed | Unbounded fan-out |
| Exceptions vanish | Unawaited task / fire-and-forget |
| Results in the wrong order | Assuming completion order matches submission |
| Shutdown hangs | Routines not signalled, or a blocking send on a full channel |
| Passes locally, fails in CI | A real race exposed by different timing — run `-race` |
| Throughput flat as workers increase | Contention on one lock, or the bottleneck is downstream |
