---
quiz: "Class 11 — Multicore, Coherence and the .NET Memory Model: concepts"
tags:
  foundations: "Foundations: coherence vs. consistency, atomic vs. ordered"
  coherence: "Cache coherence, false and true sharing"
  memory-model: "Consistency models and the .NET memory model"
  scaling: "Partitioning and parallel scaling"
---

## foundations

Q: The course separates cache coherence from memory consistency. Which statement draws the line between them correctly?
- Coherence orders all of a thread's writes across every address; consistency only keeps the cached copies of one line equal
- Coherence is the software contract and consistency the hardware protocol; on x86 both of them reduce to MESI and no more
- Coherence matters only on Arm64, since x86 caches write through; consistency is the same on every CPU and every runtime
- Coherence is about one location, its propagation and write order; consistency, the order of writes to different locations
<!-- YW5zOjM= -->
> H&P's coherence conditions are about a single location X: a thread sees its own write, other threads eventually see it, and writes to X are seen in one order by all. A consistency model says which results a program may produce across different locations: sequential consistency, x86-TSO, Arm64's weaker model, and a language model such as .NET's on top. The deck's store-buffering outcome appears with the caches perfectly coherent: what is relaxed is the visibility order of two locations.
> Ref: Aula/class-11 deck, "Definition 3: coherence (H&P 6e §5.2, printed p. 378)", "Definition 4: memory consistency model", "Mechanism: the store buffer (x86-TSO)"; rules/11_multicore-memory-model.md, Key concepts (Coherence; Consistency models); H&P 6e §5.2, §5.6

Q: Thread 1 runs `x = 1; r1 = y;` and thread 2 runs `y = 1; r2 = x;`, with `x = y = 0` at the start. Which models allow the outcome $(r_1, r_2) = (0, 0)$, and what removes it?
- SC allows $(0,0)$ only if a thread migrates; x86 never shows it; a `Volatile.Write` followed by a `Volatile.Read` would remove it anyway
- SC forbids $(0,0)$; x86-TSO allows it through the store buffer; a full fence between each store and load removes it, Volatile does not
- SC and TSO both forbid $(0,0)$; only Arm64 allows it; `Volatile.Write` for the two stores and `Volatile.Read` for the two loads remove it
- SC allows $(0,0)$, since any interleaving may run; TSO forbids it; a `lock` around each thread's load alone removes it on every CPU
<!-- YW5zOjE= -->
> Under SC one total order respects program order: if $r_1 = 0$ then $W_x < R_y < W_y < R_x$, so $r_2 = 1$. The proof uses only the store-to-load order, which TSO relaxes: each store waits in a store buffer while the later load reads the cache. Release-then-acquire leaves exactly that pair free, so Volatile does not help; a full fence (`Interlocked.MemoryBarrier()`, or the store done with `Interlocked.Exchange`) does. Measured on the deck's i7-9750H: about 90% of trials gave $(0,0)$ without the fence, 0 with it.
> Ref: Aula/class-11 deck, "Motivation 3: an outcome “impossible” by interleaving", "Proposition 5: SC forbids the store-buffer outcome", "Proposition 7: release/acquire does not fix store buffering"; rules/11_multicore-memory-model.md, Key concepts (Consistency models; .NET memory model); H&P 6e §5.6

Q: Two threads read and write an aligned int field with ordinary, non-volatile accesses. What does the .NET memory model guarantee?
- Each access is atomic and ordered, so all threads see the writes in one global order
- Each access is atomic, so no value tears, but the accesses are not ordered across threads
- Each access is ordered, but an int write can tear on Arm64 unless it uses Interlocked
- Each access is neither atomic nor ordered, so even reading the field needs a lock
<!-- YW5zOjE= -->
> Ordinary reads and writes of properly aligned primitives up to pointer size are atomic, so no torn values, but they are not ordered: the JIT and the CPU may reorder them. Ordering comes from Volatile, Interlocked, lock or barriers. Atomic is also not read-modify-write: `x++` is a load, an add and a store, and two threads can lose updates. A single global order is sequential consistency, which neither x86 nor Arm64 provides by default.
> Ref: Aula/class-11 deck, "Definition 5: data race, atomicity, tearing", "The .NET memory model in one frame"; rules/11_multicore-memory-model.md, Key concepts (.NET memory model); Richter 4e ch 29 Primitive Thread Synchronization Constructs

## coherence

Q: Under MESI, what must happen before a core can write to a cache line that other cores hold in the Shared state?
- The core must gain exclusive ownership, which invalidates the copies held by other cores
- The core writes its copy at once and the other cores pick up the change at their next fence
- The core sends the new value to every other core, which update their Shared copies in place
- The core writes straight to DRAM and leaves the line Shared, so the other copies stay valid
<!-- YW5zOjA= -->
> MESI keeps a single-writer-or-many-readers invariant per line: a write needs the line in M, so the other copies go Invalid, and the next reader elsewhere takes a coherence miss and pulls the line across the interconnect. The E state lets a core that read private data write it without any bus transaction. MESI is an invalidation protocol, so other caches are not updated in place, and coherence does not wait for fences.
> Ref: Aula/class-11 deck, "MESI: four states per line, per cache", "Proposition 1: single writer or many readers", "MESI walk-through: two cores, one line"; rules/11_multicore-memory-model.md, Key concepts (Coherence); H&P 6e ch 5 Thread-Level Parallelism

Q: All threads call Interlocked.Increment on one shared counter, and the scaling is poor. Why does padding the counter to its own line not help?
- Padding moves the counter off the stack, and Interlocked only works fast on stack memory
- Padding breaks the alignment that Interlocked needs, so the CPU splits each atomic in two
- This is true sharing: every thread writes the same line, so it serializes however padded
- This is false sharing of the lock prefix, which padding cannot reach since it is in the core
<!-- YW5zOjI= -->
> Padding separates different variables; here every thread updates the same variable, so each `lock inc` needs the line in M and the increments run one at a time, with a transfer whenever the next one comes from another core. The deck measured 6173 ms at 4 threads and 8988 ms at 6, while padded and local variants stayed flat. The fix is per-thread accumulation merged once, not layout.
> Ref: Aula/class-11 deck, "Proposition 4: a shared atomic counter does not scale", "Worked example 5: measured answer"; rules/11_multicore-memory-model.md, Key concepts (True sharing / contention); H&P 6e ch 5 Thread-Level Parallelism

Q: The course pads per-thread counters with `[StructLayout(LayoutKind.Explicit, Size = 128)] struct PaddedLong { [FieldOffset(64)] public long Value; }`. What do the size 128 and the offset 64 each buy?
- Size 128 makes the struct 128-byte aligned in arrays; offset 64 keeps the value away from the object header in the struct
- Size 128 fills two lines so the JIT keeps the value in a register; offset 64 lets each atomic skip the lock prefix on x64
- Size 128 matches the x64 line size, so each value fills exactly one line; offset 64 is padding needed only on Arm64 cores
- Size 128 puts array elements 128 B apart, past adjacent-line pairs; offset 64 keeps the value's line inside the struct itself
<!-- YW5zOjM= -->
> Array data is only 8-aligned, so alignment cannot be assumed; a 128-byte stride keeps two values out of one 64-byte line and out of one aligned 128-byte pair (adjacent-line prefetcher, 128-byte Arm64 lines). With the value at $s + 64$ for any 8-aligned start $s$, its line lies inside $[s+8, s+128)$: only the struct's own padding. With offset 0, up to 56 bytes before the struct (an array's length and method table, or earlier fields) can share the line; the deck measured 353 ms (offset 0) against 131 ms (offset 64). CoreLib's own padded types also put a padding line before the hot field. Cheaper still: accumulate locally and merge once.
> Ref: Aula/class-11 deck, "The fix: give each hot value its own line", "Proposition 3: offset 64 isolates the value wherever the struct lands", "Does it matter? The JIT re-reads the length every iteration", "What the BCL does (read by reflection on this machine)"; rules/11_multicore-memory-model.md, Key concepts (False sharing)

## memory-model

Q: A loader thread runs `_config = c; _ready = true;` and reader threads run `if (_ready) Use(_config);`, all with plain field accesses. What can a reader observe, and what is the minimal correct fix?
- Nothing wrong on any CPU, since aligned reference writes are atomic; an `Interlocked` flag would only add speed
- `_ready` true with a stale `_config`, as Arm64 or the JIT may reorder; fix: `Volatile.Write` and `Volatile.Read` of `_ready`
- `_ready` true with a stale `_config` on x86 only; fix: `Volatile.Write` of `_ready`, since a release also orders the reader
- A torn `_config` reference on 64-bit cores; fix: a full fence after each line, since only fences make writes atomic
<!-- YW5zOjE= -->
> This is message passing. The release write keeps the `_config` write before the flag write; the acquire read keeps the `_config` read after the flag read; when the acquire sees the release, `_config` is visible. Both halves are needed: a plain read can be reordered by Arm64 or hoisted by the JIT, and x86's in-order stores and loads do not stop the JIT. Atomicity is not the issue: an aligned reference cannot tear.
> Ref: Aula/class-11 deck, "Litmus test 2: message passing (MP)", "Proposition 6: release/acquire makes publication safe", "Worked example 6: answers"; rules/11_multicore-memory-model.md, Key concepts (.NET memory model); Richter 4e ch 29

Q: A worker loops on while (!_stop) with a plain bool field. It stops in Debug but hangs forever in Release. Why?
- The JIT may hoist the read of _stop out of the loop, so the loop never sees the update
- The bool field tears on 64-bit cores, so the worker reads a half-written value forever
- Release builds pin the field in L1, so coherence never delivers the other thread's write
- Release builds run the worker on a separate process, so the field is never shared at all
<!-- YW5zOjA= -->
> The compiler may keep a non-volatile field in a register and hoist the load out of the loop: the deck's listing reads `Stop` once and then jumps to itself forever. Debug and tier-0 code reload the field, so the bug hides until tier 1. Reading the flag with Volatile.Read (or declaring it volatile) reloads it every iteration. Aligned primitive reads cannot tear, and coherence does deliver the write; the code simply never reads memory again.
> Ref: Aula/class-11 deck, "Motivation 2: a loop that never stops", "The stop flag, fixed — and the code it becomes", "Pitfalls 2: ordering"; rules/11_multicore-memory-model.md, Key concepts (.NET memory model) and Common pitfalls; Richter 4e ch 29

## scaling

Q: Parallel.For(0, n, i => sum each element) with a body of a few nanoseconds runs slower than the sequential loop. What does the class recommend?
- Range partitioning with Partitioner.Create and per-task local state merged once per task
- Raising the thread pool's minimum thread count so more cores pick up the tiny work items
- Wrapping each element's work in Task.Run so the scheduler can balance the load per item
- Switching every add to Interlocked.Add so the shared total no longer needs a final merge
<!-- YW5zOjA= -->
> Parallel.For makes a delegate call per element, so for cheap bodies the scheduling overhead dominates. Partitioner.Create(0, n, chunk) hands out contiguous ranges, and localInit/localFinally keep a private total per task, merged with one atomic per task; the result is asserted equal to the serial sum. Interlocked on a shared total adds true sharing on top of the overhead.
> Ref: Aula/class-11 deck, "Partitioning: coarse ranges and local state", "Pitfalls 3: locks and measurement"; rules/11_multicore-memory-model.md, Key concepts (Partitioning); Richter 4e ch 27 Compute-Bound Asynchronous Operations

Q: A scaling curve rises well up to the number of physical cores and then flattens even though Environment.ProcessorCount is twice that. What explains the flat top?
- NUMA: past the physical core count, all memory comes from the remote socket's DRAM
- Amdahl: the serial fraction grows with thread count, so extra threads add serial work
- SMT: two logical cores share one physical core's execution units, so they add little
- False sharing: logical cores share an L1 cache, so their writes invalidate each other
<!-- YW5zOjI= -->
> Environment.ProcessorCount counts logical processors, and SMT siblings share one physical core's execution units, so they add little to a compute-bound loop. In the deck's worked example, 12 threads on 6 cores gave only 13% over 6 threads; efficiency is stated per physical core ($E = 0.87$ there), with the SMT gain reported separately. Amdahl's serial fraction is fixed, not growing; the bend comes from shared hardware, plus turbo, bandwidth and coherence effects.
> Ref: Aula/class-11 deck, "Definition 7: speedup and efficiency", "Work, span and what bends real curves", "Worked example 7: steps and answer"; rules/11_multicore-memory-model.md, Key concepts (Parallel performance); H&P 6e ch 5 Thread-Level Parallelism
