---
quiz: "Class 12 — Lock-free Synchronization and Concurrent Data Structures: concepts"
tags:
  foundations: "Foundations: linearizability, progress conditions and CAS"
  cas: "CAS retry loops"
  aba: "ABA and contention"
  structures: "BCL concurrent structures and the SPSC ring buffer"
  empirics: "Measuring it: waiting policies"
---

## foundations

Q: What does it mean for a concurrent operation to be linearizable?
- It appears to take effect atomically at one instant between its call and its return
- It runs its steps in the same order on every core, regardless of the memory model
- It completes in a bounded number of steps, no matter how other threads are scheduled
- It never runs at the same time as another operation, since a lock serializes them all
<!-- YW5zOjA= -->
> Linearizability means each operation seems to happen atomically at a single linearization point inside its call interval, usually the successful CAS (or, for a read-only outcome, the read that decided it). Operations that do not overlap keep their real-time order; overlapping ones may be ordered either way. A bounded step count is wait-freedom, a progress property, not a correctness one, and linearizable objects need not be lock-based.
> Ref: Aula/class-12 deck, "Definition 1: objects, operations, histories", "Definition 2: linearizability"; rules/12_lock-free.md, Key concepts (Progress guarantees); Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §3.4

Q: What distinguishes a lock-free algorithm from a wait-free one?
- Lock-free uses no locks at all, while wait-free also uses no atomic read-modify-write instructions
- Lock-free finishes when a thread runs alone, while wait-free needs every thread to run together
- Lock-free bounds every thread's step count, while wait-free only guarantees system-wide progress
- Lock-free guarantees some thread progresses, while wait-free bounds every thread's own steps
<!-- YW5zOjM= -->
> Under a scheduler that may stop any thread at any point: lock-free means some operation always completes (one thread may starve); wait-free means every operation completes in a bounded number of its own steps. Wait-free implies lock-free implies obstruction-free (finishing when running alone); a CAS retry loop is lock-free but not wait-free, since each failure only proves another thread succeeded. The reversed definition is the usual trap.
> Ref: Aula/class-12 deck, "Definition 3: progress conditions", "Proposition 1: the hierarchy", "Proposition 2: a CAS retry loop is lock-free, not wait-free"; rules/12_lock-free.md, Key concepts (Progress guarantees); Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §3.8

Q: What does Interlocked.CompareExchange(ref loc, newValue, expected) do?
- Writes newValue unconditionally and returns whether the old value was equal to expected
- Writes newValue only if loc equals expected, and returns the value it found in loc
- Waits until loc equals expected, then writes newValue and returns the new contents
- Writes newValue only if loc differs from expected, and returns the value it wrote
<!-- YW5zOjE= -->
> CAS writes the new value only when the location still holds the expected one, and always returns the value it saw; the caller compares that with expected to know whether it won. Note the argument order: new before expected. It never waits, references compare by identity and doubles by bits, and in .NET it is a full fence; on x64 it is one `lock cmpxchg`.
> Ref: Aula/class-12 deck, "Definition 4: compare-and-swap", "CAS in machine code"; rules/12_lock-free.md, Key concepts (Atomic primitives); Richter 4e ch 29 Primitive Thread Synchronization Constructs

## cas

Q: A CAS retry loop allocates a new node and writes a log line in each iteration before attempting the CAS. What goes wrong under contention?
- The CAS turns into a lock, since logging inside the loop forces the CPU to serialize the threads
- The log line acts as a full fence, which makes the CAS fail on every attempt after the first
- Every failed attempt repeats the allocation and the log line, so side effects multiply
- The new node is lost on success, since the CAS returns the old value instead of the new one
<!-- YW5zOjI= -->
> A CAS loop is correct only if the work before the CAS is pure: on failure the whole body runs again, so allocations, logging or I/O repeat once per failed attempt, and the longer read-to-CAS window raises the failure rate. Compute the new value from the value CAS returned, compare against the value the decision was based on, and keep side effects outside the loop.
> Ref: Aula/class-12 deck, "The CAS retry loop", "Worked example 3: answers", "Pitfalls 1: CAS loops"; rules/12_lock-free.md, Key concepts (CAS loop pattern) and Common pitfalls; Richter 4e ch 29

## aba

Q: A lock-free stack in C# identifies nodes by indices into a pooled array and recycles freed slots. Why is it exposed to ABA, and what fixes it?
- The GC may move the array during a CAS; pinning the pool with fixed prevents the stale read
- The indices can tear on 64-bit cores; storing them in Volatile fields makes the CAS reliable
- A slot can be freed and reused while a thread holds its stale index; pack a version tag with it
- The pool is not thread-safe; wrapping Rent and Return in a lock removes the stale assumption
<!-- YW5zOjI= -->
> With fresh node objects the GC cannot reuse a node while any thread still references it, so a Treiber stack of objects has no classic ABA. Indices into arrays, pooled nodes or packed integers bring it back: index 0 is popped, reused and pushed again, and a delayed CAS succeeds with a stale successor. Packing a 32-bit version with the index into one long makes every change produce new bits (the deck's replay: version 3 vs 6, CAS fails); it fails only after $2^{32}$ operations during one delay.
> Ref: Aula/class-12 deck, "Definition 6: the ABA problem", "Proposition 4: the GC removes classic ABA for fresh nodes", "Version tags: make every change produce new bits", "Worked example 4 (list L12 Q9): ABA in an index-based pool stack"; rules/12_lock-free.md, Key concepts (ABA); Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §10.6

Q: Under heavy contention, why can a lock-free shared counter be slower than per-thread counters that are merged on read?
- Lock-free counters force a context switch on each failed CAS, which per-thread counters avoid
- Every thread's CAS hits one cache line, so they serialize there and failed attempts waste work
- Lock-free counters must be padded to 128 bytes, which overflows the L1 cache with every thread
- Per-thread counters skip the memory model, so their writes do not need to be visible to others
<!-- YW5zOjE= -->
> A CAS needs its line in M, so $k$ contending threads succeed at most once per ownership transfer and the other $k-1$ fail, each failure still costing a transfer: throughput can drop as threads are added. Sharding into per-core or per-thread counters merged on read removes the hot line; backoff lowers traffic but adds no capacity. A failed CAS does not context-switch; it just retries.
> Ref: Aula/class-12 deck, "Proposition 5: contention on one CAS location", "Remedies for contention"; rules/12_lock-free.md, Key concepts (Contention); Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, ch 7

## structures

Q: Two threads call ConcurrentDictionary.GetOrAdd(key, factory) for the same missing key at the same time. What can happen?
- The factory may run twice, but only one of the results is stored and returned to both
- The factory runs exactly once, since GetOrAdd holds the stripe lock while it executes
- Both results are stored under the key, and a later lookup returns whichever came last
- The second call throws, since the key was added by the first while it was still looking
<!-- YW5zOjA= -->
> Reads are lock-free, and GetOrAdd does not run user code under its stripe lock (that could block every key of the stripe or deadlock), so racing callers may each run the factory; one result is stored and both get it. The deck observed 2 runs, one value, Count = 1. To run an expensive factory once, store a `Lazy<V>` and read `.Value`.
> Ref: Aula/class-12 deck, "ConcurrentDictionary, ConcurrentBag, Channel<T>", "Worked example 6: answers (all observed on this machine)"; rules/12_lock-free.md, Key concepts (BCL structures); Richter 4e ch 30 Hybrid Thread Synchronization Constructs

Q: In a single-producer/single-consumer ring buffer, the producer writes a slot and then publishes it with Volatile.Write on tail. What breaks on Arm64 if a plain write is used instead?
- The tail counter wraps around early, so the consumer reads slots that were already consumed
- The consumer may see the new tail before the slot's data, and read a stale or empty slot
- The producer may overwrite a slot the consumer is still reading, since head is not checked
- The plain write tears the 64-bit tail, so the consumer sees half of the new counter value
<!-- YW5zOjE= -->
> The release on the tail write keeps the earlier slot write from moving after it, and the consumer's acquire read of tail keeps the slot read from moving before it; the mirror pair on head stops the producer overwriting an unread slot. Arm64 may reorder stores to different addresses, so without release the index can become visible before the data. x86's TSO hides this: a sequence-number stress test passes there with or without the release, which is why it must also run on Arm64.
> Ref: Aula/class-12 deck, "Proposition 6: the ring is a correct FIFO without any RMW", "Worked example 5: answers (a)–(d)", "Worked example 5: the stress test (e)"; rules/12_lock-free.md, Key concepts (SPSC ring buffer); Richter 4e ch 29

Q: An SPSC ring keeps head and tail in separate PaddedLong fields (128 B, value at offset 64), yet on the deck's laptop it ran about 2× slower than ConcurrentQueue<long>, no faster than an unpadded ring. What explains it, and what made a ring faster than the queue?
- The padding was too small for 128-byte lines; padding each index out to 256 bytes made it the fastest structure
- Volatile reads and writes are full fences on x64; replacing them with Interlocked operations removed the stalls
- The power-of-two mask was slower than a modulo; computing each slot index with % let the ring overtake the queue
- Each side read the other's index every call, true sharing; caching it, refreshed only on full or empty, did
<!-- YW5zOjM= -->
> Padding removes false sharing only. Each index is written by one core and read by the other on every operation, so each call takes a coherence miss. Keeping a private copy of the other side's index, refreshed only when the ring looks full (or empty), stays correct because the cached head is a lower bound on the real one; it cut the median from 974 ms to 435 ms, about 7% ahead of ConcurrentQueue's 468 ms, within the run-to-run spread. On x64, Volatile reads and writes are plain `mov`s.
> Ref: Aula/class-12 deck, "Motivation 3: a hand-made queue is not automatically faster", "Why the textbook ring was slow: who reads which line", "Why the cached ring is still correct — and faster", "Empirical side 4: reading the console measurement"; rules/12_lock-free.md, Key concepts (SPSC ring buffer)

## empirics

Q: An SPSC stress test calls spin.SpinOnce() whenever the ring is full or empty and spin.Reset() after each success. It moves $2\times10^7$ items correctly but takes 80 to 118 s, with the CPU about 99% idle. What happened, and what fixes it?
- SpinOnce took a lock on every call, so both threads serialized on it; a Monitor.Wait() loop restored the speed
- The ring overflowed and each retry rescanned every slot; Array.Resize() to twice the size removed the waits
- Both threads reached SpinWait's Thread.Sleep(1) phase and moved one lap per sleep; SpinOnce(sleep1Threshold: -1)
- The JIT hoisted the index reads out of the loop, so each side waited on a timer tick; Volatile.Read() fixed it
<!-- YW5zOjI= -->
> SpinOnce escalates from spinning to Yield, Sleep(0) and finally Sleep(1), which on Windows can last longer than 1 ms. The consumer drains the ring and sleeps, the producer refills it in microseconds and sleeps too: about 5 ms per lap of 1024 items. Passing `sleep1Threshold: -1`, or using `Thread.SpinWait(1)`, never sleeps: 0.44 to 0.53 s, about 200× faster. The data structure was correct throughout; the waiting policy decided its performance. For long waits, block properly (a Channel, an event) instead of spinning.
> Ref: Aula/class-12 deck, "Motivation 2: the waiting policy is part of the algorithm", "Empirical side 2: the SpinWait lockstep, measured", "Pitfalls 3: waiting, contracts, testing"; rules/12_lock-free.md, Common pitfalls
