---
quiz: "Class 11 — Multicore, Coherence and the .NET Memory Model: concepts"
tags:
  coherence: "Cache coherence, false and true sharing"
  memory-model: "Consistency models and the .NET memory model"
  scaling: "Locks, partitioning and parallel scaling"
---

## coherence

Q: Under MESI, what must happen before a core can write to a cache line that other cores hold in the Shared state?
- The core must gain exclusive ownership, which invalidates the copies held by other cores
- The core writes its copy at once and the other cores pick up the change at their next fence
- The core sends the new value to every other core, which update their Shared copies in place
- The core writes straight to DRAM and leaves the line Shared, so the other copies stay valid
<!-- YW5zOjA= -->
> A write requires exclusive ownership: the other copies go Invalid, the writer's line becomes Modified, and the next reader elsewhere takes a coherence miss and pulls the line across the interconnect. MESI is an invalidation protocol, so other caches are not updated in place, and coherence does not wait for fences.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Coherence); H&P 6e ch 5 Thread-Level Parallelism

Q: Two threads each increment their own long counter, and the two counters sit in the same 64-byte line. Why is this slow, and what is the best fix?
- The counters tear under concurrent writes; switching each increment to Interlocked fixes it
- The JIT keeps both counters in one register; marking both volatile forces separate updates
- The line is locked by each write; taking a lock around both counters removes the contention
- The line ping-pongs between cores; accumulate in a local per thread and merge once at the end
<!-- YW5zOjM= -->
> Coherence works on lines, not variables: each write steals the line from the other core, so the "independent" counters serialize. Giving each thread its own line helps, but accumulating in a local and merging once removes the shared writes entirely. Interlocked keeps every write on the shared line, so it does not fix the ping-pong.
> Ref: rules/11_multicore-memory-model.md, Key concepts (False sharing) and Common pitfalls; H&P 6e ch 5 Thread-Level Parallelism

Q: All threads call Interlocked.Increment on one shared counter, and the scaling is poor. Why does padding the counter to its own line not help?
- Padding moves the counter off the stack, and Interlocked only works fast on stack memory
- Padding breaks the alignment that Interlocked needs, so the CPU splits each atomic in two
- This is true sharing: every thread writes the same line, so it serializes however padded
- This is false sharing of the lock prefix, which padding cannot reach since it is in the core
<!-- YW5zOjI= -->
> Padding separates different variables; here every thread updates the same variable, so the line must move between cores on every atomic. Atomic read-modify-writes are cheap uncontended and expensive when the line migrates. The fix is per-thread accumulation merged once, not layout.
> Ref: rules/11_multicore-memory-model.md, Key concepts (True sharing / contention); H&P 6e ch 5 Thread-Level Parallelism

## memory-model

Q: Which reordering does the x86-TSO memory model allow?
- A load moving ahead of an earlier load from a different address, due to out-of-order issue
- A load completing before an earlier store to a different address, through the store buffer
- A store becoming visible before an earlier store to a different address, due to the cache
- A store becoming visible before an earlier load from the same address, due to forwarding
<!-- YW5zOjE= -->
> Each x86 core drains its stores through a FIFO store buffer, so a later load to a different address can complete before an earlier store becomes visible: store→load is the only reordering TSO allows. Stores stay in order with each other, which is why store→store reordering is a property of weaker models such as Arm64.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Consistency models); H&P 6e ch 5 Thread-Level Parallelism

Q: What does Volatile.Read guarantee in the .NET memory model?
- It is a full fence: no earlier or later memory access may cross it in either direction
- It forces the value to be read from DRAM, bypassing every cache level on the core
- It has acquire semantics: no later memory access may be moved before it by the JIT or CPU
- It has release semantics: no earlier memory access may be moved after it by the JIT or CPU
<!-- YW5zOjI= -->
> Volatile.Read is an acquire: later accesses cannot move before it. Volatile.Write is the matching release, and Interlocked operations and Thread.MemoryBarrier are the full fences. Volatile is about ordering, not about bypassing caches; coherence already keeps cached copies consistent.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model); Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: A worker loops on while (!_stop) with a plain bool field. It stops in Debug but hangs forever in Release. Why?
- The JIT may hoist the read of _stop out of the loop, so the loop never sees the update
- The bool field tears on 64-bit cores, so the worker reads a half-written value forever
- Release builds pin the field in L1, so coherence never delivers the other thread's write
- Release builds run the worker on a separate process, so the field is never shared at all
<!-- YW5zOjA= -->
> The compiler may cache a non-volatile field in a register and hoist the load out of the loop, so the change made by another thread is never re-read. Reading the flag with Volatile.Read or declaring it volatile forbids that. Aligned primitive reads cannot tear, and coherence does deliver the write; the problem is that the code never reads memory again.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Consistency models, .NET memory model) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: Two threads read and write an aligned int field with ordinary, non-volatile accesses. What does the .NET memory model guarantee?
- Each access is atomic and ordered, so all threads see the writes in one global order
- Each access is atomic, so no value tears, but the accesses are not ordered across threads
- Each access is ordered, but an int write can tear on Arm64 unless it uses Interlocked
- Each access is neither atomic nor ordered, so even reading the field needs a lock
<!-- YW5zOjE= -->
> Ordinary reads and writes of properly aligned primitives up to pointer size are atomic, so no torn values, but they are not ordered: the JIT and the CPU may reorder them. Ordering comes from Volatile, Interlocked, lock or barriers. A single global order is sequential consistency, which neither x86 nor Arm64 provides by default.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model); Richter 4e ch 29 Primitive Thread Synchronization Constructs

## scaling

Q: When is SpinLock appropriate, and which mistake makes it silently wrong?
- For critical sections that block on I/O; storing it in a class field makes it unsafe
- For any long section under contention; forgetting await before Enter makes it unsafe
- For sections shared across processes; creating it per thread makes it a separate lock
- For very short critical sections; copying the struct makes each copy a separate lock
<!-- YW5zOjM= -->
> SpinLock spins without blocking, so it suits only very short critical sections and never surrounds blocking calls. It is a mutable struct: a copy, including one made by a readonly field access, is a different lock, so the mutual exclusion silently disappears. Long or blocking sections belong to lock or hybrid constructs that block in the kernel.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Locks) and Common pitfalls; Richter 4e ch 29 Primitive Thread Synchronization Constructs

Q: Parallel.For(0, n, i => sum each element) with a body of a few nanoseconds runs slower than the sequential loop. What does the class recommend?
- Range partitioning with Partitioner.Create and per-task local state merged once per task
- Raising the thread pool's minimum thread count so more cores pick up the tiny work items
- Wrapping each element's work in Task.Run so the scheduler can balance the load per item
- Switching every add to Interlocked.Add so the shared total no longer needs a final merge
<!-- YW5zOjA= -->
> Parallel.For makes a delegate call per element, so for cheap bodies the scheduling overhead dominates. Partitioner.Create(0, n, chunk) hands out ranges, and localInit/localFinally keep a private total per task, merged once. Interlocked on a shared total adds true sharing on top of the overhead.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Partitioning) and Common pitfalls; Richter 4e ch 27 Compute-Bound Asynchronous Operations

Q: A scaling curve rises well up to the number of physical cores and then flattens even though Environment.ProcessorCount is twice that. What explains the flat top?
- NUMA: past the physical core count, all memory comes from the remote socket's DRAM
- Amdahl: the serial fraction grows with thread count, so extra threads add serial work
- SMT: two logical cores share one physical core's execution units, so they add little
- False sharing: logical cores share an L1 cache, so their writes invalidate each other
<!-- YW5zOjI= -->
> Environment.ProcessorCount counts logical processors, and SMT siblings share one physical core's execution units, so they add little to a compute-bound loop. A scaling plot should mark physical versus logical cores. Amdahl's serial fraction is fixed, not growing; the bend comes from shared hardware, plus turbo, bandwidth and coherence effects.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Parallel performance) and Common pitfalls; H&P 6e ch 5 Thread-Level Parallelism
