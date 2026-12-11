---
quiz: "Class 12 — Lock-free Synchronization and Concurrent Data Structures: concepts"
tags:
  cas: "CAS loops and progress guarantees"
  aba: "ABA and contention"
  structures: "BCL concurrent structures and the SPSC ring buffer"
---

## cas

Q: What does Interlocked.CompareExchange(ref loc, newValue, expected) do?
- Writes newValue unconditionally and returns whether the old value was equal to expected
- Writes newValue only if loc equals expected, and returns the value it found in loc
- Waits until loc equals expected, then writes newValue and returns the new contents
- Writes newValue only if loc differs from expected, and returns the value it wrote
<!-- YW5zOjE= -->
> CAS writes the new value only when the location still holds the expected one, and always returns the value it saw; the caller compares that with expected to know whether it won. It never waits: on failure it returns at once, and the caller retries with the returned value. In .NET it is also a full fence.
> Ref: rules/12_lock-free.md, Key concepts (Atomic primitives); Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: A CAS retry loop allocates a new node and writes a log line in each iteration before attempting the CAS. What goes wrong under contention?
- The CAS turns into a lock, since logging inside the loop forces the CPU to serialize the threads
- The log line acts as a full fence, which makes the CAS fail on every attempt after the first
- Every failed attempt repeats the allocation and the log line, so side effects multiply
- The new node is lost on success, since the CAS returns the old value instead of the new one
<!-- YW5zOjI= -->
> A CAS loop is correct only if the work before the CAS is pure: on failure the whole body runs again, so allocations, logging or I/O repeat once per failed attempt. Compute the new value from the value CAS returned and keep side effects outside the loop. Logging does not turn the CAS into a lock; it just multiplies the work.
> Ref: rules/12_lock-free.md, Key concepts (CAS loop pattern) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: What distinguishes a lock-free algorithm from a wait-free one?
- Lock-free uses no locks at all, while wait-free also uses no atomic read-modify-write instructions
- Lock-free finishes when a thread runs alone, while wait-free needs every thread to run together
- Lock-free bounds every thread's step count, while wait-free only guarantees system-wide progress
- Lock-free guarantees some thread progresses, while wait-free bounds every thread's own steps
<!-- YW5zOjM= -->
> Lock-free: some thread always makes progress, though individual threads may starve. Wait-free: every thread finishes in a bounded number of its own steps. The reversed definition is the usual trap. Finishing when running alone is the weaker obstruction-free guarantee, and both lock-free and wait-free code normally use atomics.
> Ref: rules/12_lock-free.md, Key concepts (Progress guarantees); Herlihy, Shavit et al. *The Art of Multiprocessor Programming* 2e (gap book, not on disk)

Q: What does it mean for a concurrent operation to be linearizable?
- It appears to take effect atomically at one instant between its call and its return
- It runs its steps in the same order on every core, regardless of the memory model
- It completes in a bounded number of steps, no matter how other threads are scheduled
- It never runs at the same time as another operation, since a lock serializes them all
<!-- YW5zOjA= -->
> Linearizability means each operation seems to happen atomically at a single linearization point inside its call interval, usually the successful CAS. A bounded step count is wait-freedom, a progress property, not a correctness one, and linearizable objects need not be lock-based.
> Ref: rules/12_lock-free.md, Key concepts (Progress guarantees); Herlihy, Shavit et al. *The Art of Multiprocessor Programming* 2e (gap book, not on disk)

## aba

Q: A lock-free stack in C# identifies nodes by indices into a pooled array and recycles freed slots. Why is it exposed to ABA, and what fixes it?
- The GC may move the array during a CAS; pinning the pool with fixed prevents the stale read
- The indices can tear on 64-bit cores; storing them in Volatile fields makes the CAS reliable
- A slot can be freed and reused while a thread holds its stale index; pack a version tag with it
- The pool is not thread-safe; wrapping Rent and Return in a lock removes the stale assumption
<!-- YW5zOjI= -->
> With fresh node objects the GC cannot reuse a node while any thread still references it, so a Treiber stack of objects has no classic ABA. Indices into arrays, pooled nodes or packed integers bring it back: A is popped, its slot reused, A reappears, and a delayed CAS succeeds on a stale assumption. A version counter packed with the index into a long makes the old value differ.
> Ref: rules/12_lock-free.md, Key concepts (ABA) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: Under heavy contention, why can a lock-free shared counter be slower than per-thread counters that are merged on read?
- Lock-free counters force a context switch on each failed CAS, which per-thread counters avoid
- Every thread's CAS hits one cache line, so they serialize there and failed attempts waste work
- Lock-free counters must be padded to 128 bytes, which overflows the L1 cache with every thread
- Per-thread counters skip the memory model, so their writes do not need to be visible to others
<!-- YW5zOjE= -->
> Lock-free does not mean fast: all threads CAS-ing one location serialize on its cache line, and each failed CAS is wasted work. Sharding into per-core or per-thread counters merged on read removes the hot line. A failed CAS does not context-switch; it just retries, which is why backoff with SpinWait also helps.
> Ref: rules/12_lock-free.md, Key concepts (Contention) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

## structures

Q: Two threads call ConcurrentDictionary.GetOrAdd(key, factory) for the same missing key at the same time. What can happen?
- The factory may run twice, but only one of the results is stored and returned to both
- The factory runs exactly once, since GetOrAdd holds the stripe lock while it executes
- Both results are stored under the key, and a later lookup returns whichever came last
- The second call throws, since the key was added by the first while it was still looking
<!-- YW5zOjA= -->
> Reads are lock-free, and GetOrAdd does not hold a lock around the factory, so racing callers may each run it; only one result is stored. The factory must therefore be safe to run more than once.
> Ref: rules/12_lock-free.md, Key concepts (BCL structures); Richter 4e ch 30 Hybrid Thread Synchronization Constructs

Q: A consumer polls a ConcurrentQueue in a loop, and producers can outrun it. What does Channel.CreateBounded with BoundedChannelFullMode.Wait offer instead?
- A lock-free queue that drops the oldest item when full, so producers never slow down
- A per-thread bag, so each producer consumes its own items without touching shared state
- A queue that spins producers on a full buffer, so they react faster than an await would
- Backpressure: producers await when the channel is full, and readers await, not spin
<!-- YW5zOjM= -->
> A bounded channel with Wait makes writers await when it is full, so a fast producer is slowed to the consumer's pace, and readers await new items instead of burning a core polling. Dropping items is a different full mode, and the per-thread design describes ConcurrentBag.
> Ref: rules/12_lock-free.md, Key concepts (BCL structures) and Common pitfalls; Richter 4e ch 30 Hybrid Thread Synchronization Constructs

Q: In a single-producer/single-consumer ring buffer, the producer writes a slot and then publishes it with Volatile.Write on tail. What breaks on Arm64 if a plain write is used instead?
- The tail counter wraps around early, so the consumer reads slots that were already consumed
- The consumer may see the new tail before the slot's data, and read a stale or empty slot
- The producer may overwrite a slot the consumer is still reading, since head is not checked
- The plain write tears the 64-bit tail, so the consumer sees half of the new counter value
<!-- YW5zOjE= -->
> The release on the tail write keeps the earlier slot write from moving after it, and the consumer's acquire read of tail keeps the slot read from moving before it. Arm64 may reorder stores to different addresses, so without release the index can become visible before the data. x86's TSO hides this, which is why testing only on x86 misses it.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: Why should the head and tail indices of an SPSC ring buffer sit on separate cache lines?
- So the GC can trace them separately, since indices on one line are scanned as one object
- So the slots stay aligned, since the array cannot start on a line boundary otherwise
- So the CAS on each index succeeds, since CAS fails when two indices share one line
- So the writes of each side do not keep stealing the line the other side is using
<!-- YW5zOjM= -->
> The producer owns tail and the consumer owns head; if both share a line, every update by one side invalidates the other's copy, which is false sharing. Padding them apart, and optionally caching the other side's last-seen index, avoids that traffic. The SPSC ring needs no CAS at all: each index has a single writer.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs
