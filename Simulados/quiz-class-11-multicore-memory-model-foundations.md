---
quiz: "Class 11 — Multicore, Coherence and the .NET Memory Model: foundations"
tags:
  foundations: "Foundations: coherence, consistency and which model to write to"
  formal-setup: "The models: MESI states and hardware ordering rules"
  conditions: "When a publication or a litmus outcome is guaranteed"
  assumptions: "Assumptions behind padding and scaling bounds, and what each buys"
  formal-results: "Stating the Interlocked and volatile guarantees"
  empirics: "Measuring it: false-sharing labs, speedup and efficiency"
---

## foundations

Q: Cache coherence and memory consistency are two separate guarantees on a multicore chip. Which pairing of what each one promises is correct?
- Coherence orders writes to different lines globally; consistency keeps each cached copy of one line up to date on every core
- Coherence and consistency are two names for MESI, which together give sequential consistency on every multicore chip
- Coherence makes all cores agree on each line's value; consistency rules the order in which writes to different lines appear
- Coherence holds only on x86, where TSO enforces it; consistency holds only on Arm64, where barriers are needed to get it
<!-- YW5zOjI= -->
> Coherence is per line: the protocol keeps a single writer or many readers, so all cores agree on that line's value. Consistency is about order across lines: when one core's writes to `x` and `y` become visible to another, and in which order. The store-buffering outcome shows the difference: coherence holds on x86, yet both loads can still miss the other thread's store. Both chips are coherent; they differ in consistency.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Coherence; Consistency models); Aula/class-11 deck, "Definition 3: coherence (H&P 6e §5.2, printed p. 378)", "Definition 4: memory consistency model"; H&P 6e ch 5

Q: Shared-memory C# code must run correctly on x86-64 and on Arm64. Against which model must its correctness be argued, and why?
- Against x86-TSO, since it is the strictest hardware model in use and code correct there is correct on any weaker machine
- Against sequential consistency, since .NET guarantees one global interleaving of every ordinary read and write
- Against the Arm64 hardware model, since it is the weakest one in use and so covers every reordering the code can meet
- Against the .NET memory model, since the JIT may also reorder ordinary accesses and Arm64 reorders more than x86 does
<!-- YW5zOjM= -->
> Two layers reorder: the hardware (TSO on x86, a weak model on Arm64) and the compiler (Roslyn and the JIT may reorder, cache values in registers and hoist loads on every CPU). Only the .NET memory model covers both, so code is written to it, using `Volatile`, `Interlocked` and locks. Reasoning from the Arm64 hardware model alone misses JIT transformations; passing on x86 proves little; and ordinary accesses are atomic (when aligned, up to pointer size) but not ordered.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model); Aula/class-11 deck, "Hardware orderings: x86 TSO vs Arm64", "The .NET memory model in one frame"

## formal-setup

Q: Under MESI, a core holds a cache line in the Exclusive state and now writes to it. Which description of the state change and the traffic it causes is correct?
- The line goes from E to M with no message, since no other cache holds a copy and the single-writer invariant holds
- The line goes from E to S and an invalidate goes to every core, since each write must be announced on the interconnect
- The line goes from E to M only after memory is updated, since Exclusive requires the cache and memory to stay equal
- The line stays in E and the write goes straight to memory, since only lines in M may be written inside a private cache
<!-- YW5zOjA= -->
> Exclusive means the only copy, clean: the core already owns the line, so a write just marks it Modified (dirty) without any message. Writes to a line in S or I are the costly case: they first send a read-for-ownership/invalidate so other copies go to I. The invariant behind both rules is "single writer or many readers per line".
> Ref: rules/11_multicore-memory-model.md, Key concepts (Coherence); Aula/class-11 deck, "MESI: four states per line, per cache", "Worked example 3 (H&P Ex. 5.4; list L11 Q6): MSI vs MESI"; Stallings 8e ch 17

Q: Consider four ordering pairs: load then later load, load then later store, store then later store, and store then later load to a different address. Which statement of what each hardware model may reorder is correct?
- x86-TSO reorders no pair at all, so it is sequentially consistent; Arm64 reorders all four pairs unless barriers are used
- x86-TSO reorders only a store with a later load to another address; Arm64 may reorder all four unless they are ordered
- x86-TSO reorders a load with a later load as well, which is why x86 and Arm64 need exactly the same barriers in practice
- x86-TSO and Arm64 both reorder only a store with a later load, but Arm64 holds more stores pending in its store buffer
<!-- YW5zOjE= -->
> Under TSO each core's stores wait in a FIFO store buffer, so a later load to a different address can complete first; that is the one reordering x86 allows, and it is why TSO is not sequential consistency. Arm64 may reorder loads and stores to different addresses freely unless they are ordered by acquire/release instructions (`ldar`/`stlr`), barriers (`dmb`) or dependencies.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Consistency models); Aula/class-11 deck, "Hardware orderings: x86 TSO vs Arm64", "Mechanism: the store buffer (x86-TSO)"; H&P 6e ch 5

## conditions

Q: A producer runs `_data = d; Volatile.Write(ref _ready, true);` and a consumer runs `if (Volatile.Read(ref _ready)) return _data;`. Under which condition is the consumer guaranteed to read `d` and not an older value?
- Whenever the consumer runs later in wall-clock time than the producer's call, whether or not it read `_ready` as true
- When its acquire read of `_ready` returns the `true` the release wrote, since all before the release is then visible
- Only if `_data` is also declared `volatile`, because acquire/release on `_ready` orders the accesses to `_ready` alone
- Only on x86 hardware, since on Arm64 a `Volatile.Read` orders loads but never shows a prior store made by another core
<!-- YW5zOjE= -->
> The release write keeps `_data = d` before it, and the acquire read keeps `return _data` after it; the guarantee links them only when the acquire actually reads the value that release wrote, on the same variable. Then everything before the release is visible after the acquire, on every platform. Being later in time is not a condition the model knows, and `_data` needs no `volatile` of its own: the pair orders the accesses around it.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model), Code patterns (Safe publication); Aula/class-11 deck, "Proposition 6: release/acquire makes publication safe", "Safe publication in code"

Q: Store-buffering test, with `x = y = 0`: thread 1 runs `x = 1; r1 = y;` and thread 2 runs `y = 1; r2 = x;`. Which change is sufficient to rule out `r1 == 0 && r2 == 0` on both x86 and Arm64?
- Make both stores `Volatile.Write` and both loads `Volatile.Read`, since release then acquire keeps the store before the load
- Run on x86 only (TSO), since that model forbids every reordering that could make both loads miss the other thread's store
- Declare `x` and `y` as `long`, since accesses up to pointer size are atomic and atomic accesses are never reordered
- Put a full fence (`Thread.MemoryBarrier()` or an `Interlocked` operation) between the store and the load in each thread
<!-- YW5zOjM= -->
> The outcome needs a store to be passed by the later load in each thread. A release forbids earlier accesses moving after it and an acquire forbids later ones moving before it; neither forbids an earlier release-store from moving after a later acquire-load, so `Volatile` does not close this window. A full fence forbids movement in both directions. x86 allows exactly this store-to-load reordering, and atomicity says nothing about order.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Consistency models; .NET memory model); Aula/class-11 deck, "Proposition 7: release/acquire does not fix store buffering", "What a fence is on x64"

## assumptions

Q: Per-thread counters are padded so each sits on its own 64-byte cache line, assuming lines are 64 bytes, move one at a time, and every padded element starts a line. Which consequence of those assumptions failing does the course act on?
- Nothing breaks, since the runtime aligns every array element to a cache line once a struct uses an explicit layout
- Padding to anything above 8 bytes suffices, since the coherence protocol tracks ownership per field, not per line
- Pair-fetching prefetchers and 128-byte Arm64 lines can still couple slots, so the course pads to 128 bytes per slot
- Padding must be dropped on Arm64, since its weaker ordering lets two cores write one line without any line transfer
<!-- YW5zOjI= -->
> Coherence works per line, so independence needs separate lines; but some Intel prefetchers pull adjacent lines in pairs and some Arm64 cores use 128-byte lines, so 64 B of separation can still leave slots coupled. Array data is also not 64-byte aligned, so `Size = 64` does not make each element start a line. The course's `PaddedLong` is 128 B with the value at offset 64, so array elements sit 128 B apart and the value's line holds nothing outside the struct. The BCL is not uniform here: on .NET 10 x64, CoreLib pads to 64-byte lines while System.Threading.Channels pads to 128. Ordering models do not change how lines move.
> Ref: rules/11_multicore-memory-model.md, Key concepts (False sharing), Common pitfalls; Aula/class-11 deck, "The fix: give each hot value its own line", "Padding: decisions and limits", "What the BCL does (read by reflection on this machine)"

Q: Amdahl's bound $S(n) \le 1/((1-p)+p/n)$, with $p$ the parallel fraction of the work and $n$ the cores, treats the cores as identical, independent and clocked at a fixed rate. Which consequence of dropping that assumption does the course name?
- Real curves bend earlier, from shared bandwidth, coherence traffic, turbo dropping as cores wake, and SMT siblings
- Measured curves can exceed the bound, since turbo raises the clock further as more cores become active in the run
- Nothing changes for the bound, since $p$ already absorbs every hardware effect when it is measured on one core
- The bound must count logical processors as $n$, since SMT siblings double the execution units of a physical core
<!-- YW5zOjA= -->
> The formula assumes each added core contributes a full, independent share of compute. Real cores share memory bandwidth, pay coherence traffic, lose turbo frequency as more of them wake, and SMT siblings share one core's execution units, so curves fall below the bound earlier than the formula predicts. Turbo works against scaling, not for it, and $p$ is a property of the work, not of the hardware.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Parallel performance); Aula/class-11 deck, "Proposition 8: Amdahl's law", "Work, span and what bends real curves"; CS:APP 3e §12.6

## formal-results

Q: A thread calls `Interlocked.Increment(ref c)` on a shared, properly aligned `int` field `c`. Which statement of what the call guarantees under the .NET memory model is correct and complete?
- It is atomic but unordered: other accesses may move across it freely, so a separate `Volatile.Write` is needed to publish
- It is atomic and acts as a release only: earlier accesses stay before it, while later accesses may move ahead of it
- It is atomic and a full fence on x86 only, since the `lock` prefix orders memory there, while on Arm64 it is only atomic
- It is atomic and a full fence on every platform: no read or write moves across it in either direction, contended or not
<!-- YW5zOjM= -->
> The memory model makes every `Interlocked` operation an indivisible read-modify-write and a full fence, in both directions, whatever the CPU; the runtime emits what each platform needs (`lock`-prefixed instructions on x64, LSE or exclusive-pair loops on Arm64). The guarantee is about correctness, not cost: contended, the call still serializes on line transfers.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model; True sharing); Aula/class-11 deck, "Atomics in machine code", "The .NET memory model in one frame"; Richter 4e ch 29

Q: A field `f` of type `int` is declared with the `volatile` modifier, and two threads run `f++` on it concurrently. Which statement of what the modifier guarantees is correct and complete?
- Each read of `f` is an acquire and each write a release, yet `f++` is still a read then a write, so updates can be lost
- Every access to `f` is a full fence, and `f++` becomes one atomic step, so concurrent increments are never lost
- Every access to `f` is atomic and ordered, but only against the JIT; the CPU may still reorder them on Arm64 hardware
- Every write to `f` is a release, but reads stay ordinary, so a reader must still call `Volatile.Read` to see the value
<!-- YW5zOjA= -->
> The `volatile` modifier gives each access the semantics of `Volatile.Read` (acquire) or `Volatile.Write` (release), at both the compiler and the hardware level. It does not fuse the read and the write of `f++` into one step: two threads can both read the same value and both write value + 1. Atomic increments need `Interlocked.Increment` or a lock; the modifier is not a full fence either.
> Ref: rules/11_multicore-memory-model.md, Key concepts (.NET memory model), Common pitfalls; Aula/class-11 deck, "Definition 5: data race, atomicity, tearing", "Worked example 1: steps and answer"

## empirics

Q: In the counting lab, the version where each thread runs `slots[t]++` on its own element of one `long[]` shows no false-sharing penalty at all against the padded version. Which threat to the measurement does the course point to?
- The array was allocated on the LOH, where the runtime pads each element out to a full cache line before it is used
- MESI tracks ownership per variable for plain `long` stores, so only `Interlocked` updates can cause line ping-pong
- The JIT may keep `slots[t]` in a register and store once at the end; check the disassembly for a store inside the loop
- Release builds turn off coherence for arrays the JIT proves are thread-local, so the slots never truly share a line
<!-- YW5zOjI= -->
> False sharing only appears if each increment is a real store to the shared line. The JIT may assume single-threaded behaviour, keep the slot in a register and write it back once, which silently turns the slow version into the local-accumulate one. The course asks for a dedicated thread per worker (so `t` is stable) and a disassembly check that the store sits inside the loop. Coherence is per line and always on; no array is padded per element.
> Ref: rules/11_multicore-memory-model.md, Key concepts (False sharing); Aula/class-11 deck, "Motivation 1: four ways to count, one laptop", "Empirical side 3: a BenchmarkDotNet counter benchmark"

Q: You report the speedup $S(n) = T_1/T_n$ and the parallel efficiency $E(n)$ of a parallel sum, where $T_k$ is the run time with $k$ workers. How must $T_1$, $n$ and $E(n)$ be taken under the course's rules?
- $T_1$ is the $n$-thread time multiplied by $n$, and $n$ is `Environment.ProcessorCount`, which counts physical cores
- $T_1$ is the same code run on one thread, $n$ is counted in physical cores, and $E(n) = S(n)/n$ is reported with it
- $T_1$ comes from a Debug build to avoid JIT effects, $n$ is in logical cores, and $E(n) = n/S(n)$, so higher is better
- $T_1$ is a single-thread run on another machine, $n$ is counted in sockets, and $E(n) = S(n) \cdot n$ as throughput
<!-- YW5zOjE= -->
> $T_1$ must be the same program on one thread, so the ratio measures parallelism and not a change of algorithm. `Environment.ProcessorCount` counts logical processors, and SMT siblings share execution units, so $n$ is physical cores. Efficiency is $S(n)/n$. Record the CPU model, core counts, line size and power plan; `[ThreadingDiagnoser]`, PerfView or `perf c2c` locate contention.
> Ref: rules/11_multicore-memory-model.md, Key concepts (Parallel performance); Aula/class-11 deck, "Definition 7: speedup and efficiency", "Worked example 7: steps and answer", "Empirical side 5: threats to a scaling measurement"
