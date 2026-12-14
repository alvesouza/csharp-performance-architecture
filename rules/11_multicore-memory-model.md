# Unit 11 - Multicore, coherence and the .NET memory model

> **Class** - 11 (deck: Aula/class-11/class-11-multicore-memory-model.pdf; lab: Labs/lab-11-multicore-memory-model/)
> **Main book** - CS:APP 3e 12.3-12.7 (concurrent programming with threads, shared variables, synchronizing threads with semaphores, using threads for parallelism, other concurrency issues); H&P 6e ch 5 Thread-Level Parallelism
> **Other refs** - Stallings 8e ch 17 Parallel Processing, ch 18 Multicore Computers; MOS 4e ch 2 Processes and Threads, ch 8 Multiple Processor Systems; Richter 4e ch 26 Thread Basics, ch 27 Compute-Bound Asynchronous Operations, ch 29 Primitive Thread Synchronization Constructs, ch 30 Hybrid Thread Synchronization Constructs; Albahari ch 14 Concurrency & Asynchrony, ch 22 Advanced Threading, ch 23 Parallel Programming; Wagner 2e items 35-42; Alls ch 14 Multi-Threaded Programming, ch 15 Parallel Programming; Watson 2e ch 4 Asynchronous Programming; Fabian ch 10 Concurrency; Fog *Optimizing software in C++* §11 Multithreading; Duffy, *Concurrent Programming on Windows* (2009) Ch. 2 (Synchronization and Time), Ch. 10 (Memory Models and Lock Freedom); Herlihy, Shavit, Luchangco, Spear, *The Art of Multiprocessor Programming* 2e (2021) Ch. 3 (Concurrent objects, §3.7 Memory consistency models), App. B (Hardware basics); Drepper, *What Every Programmer Should Know About Memory* (2007) §6.4 (Multi-Thread Optimizations); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 13 (Optimizing Multithreaded Applications, §13.4 Cache Coherence); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 8 (CPU Cache, case study False Sharing); BOTR `threading.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>; .NET memory model spec <https://github.com/dotnet/runtime/blob/main/docs/design/specs/Memory-model.md> **[URL not verified]**; McKenney (ed.), *Is Parallel Programming Hard, And, If So, What Can You Do About It?* (perfbook, v2025.12.18a, on disk, free) Ch. 3 (Hardware and its Habits, §3.2 Overheads), Ch. 5 (Counting, §5.2 Statistical Counters), Ch. 15 (Advanced Synchronization: Memory Ordering), App. C (Why Memory Barriers?)
> **Model course** - CMU 15-213 L21-24 (Concurrent Programming; Synchronization: Basic / Advanced; Thread-Level Parallelism); Cornell CS 3410 wk 13-14 (Threads; Atomicity & Synchronization; Parallel Programming); MIT 6.172 L6-8 (Multicore Programming; Races and Parallelism; Analysis of Multithreaded Algorithms); Harvard CS 61 synchronization unit

---

## Learning goals

- Explain cache coherence (MESI) and derive why two threads writing different variables on one cache line slow each other down (false sharing).
- State what x86 (TSO) and Arm64 (weakly ordered) allow to be reordered, and what the .NET memory model guarantees on top of both.
- Choose among `lock`/`System.Threading.Lock`, `Interlocked`, `Volatile`, `SpinLock` and per-thread accumulation by cost and correctness.
- Partition data-parallel work (`Parallel.For` with ranges, local state, merge) and compute speedup and parallel efficiency.
- Recognize SMT, NUMA and turbo effects in a scaling curve.

## Key concepts

**Coherence (H&P ch 5; Stallings ch 17-18).** Each core has private L1/L2; the coherence protocol keeps one consistent value per cache line. MESI states: *Modified* (dirty, exclusive), *Exclusive* (clean, exclusive), *Shared* (clean, possibly in other caches), *Invalid*. A write requires exclusive ownership: other copies are invalidated, and the next reader on another core takes a coherence miss and moves the line across the interconnect. Coherence works on **lines, not variables**.

**False sharing.** Threads update distinct variables that share a 64-byte line; every write steals the line from the other core, so the line ping-pongs and the "independent" counters serialize. Fix: give each thread its own line (padding/alignment) or, better, accumulate in a register/local and merge once. Intel's adjacent-line prefetcher pulls lines in pairs, and some Arm64 cores use 128-byte lines, so this course spaces per-thread slots 128 B apart. The BCL is not uniform: read by reflection on .NET 10 x64, CoreLib pads to 64-byte lines (`Internal.PaddingFor32` = 60 B; `ConcurrentQueue`'s `PaddedHeadAndTail` puts `Head` at 64 and `Tail` at 128), while `System.Threading.Channels` pads to 128 (its `PaddingFor32` = 124 B). The runtime's padded types put a padding line *before* the first hot field.

**True sharing / contention.** One hot variable updated by all threads (`Interlocked.Increment(ref shared)`) serializes on that line no matter how it is padded. Atomic read-modify-write instructions (`lock xadd`, `lock cmpxchg`; Arm64 `ldadd`/`ldxr`+`stxr`) are cheap uncontended and expensive when the line moves between cores.

**Consistency models.** *Sequential consistency*: one global interleaving of all operations. *x86-TSO*: each core's stores go through a FIFO store buffer, so a later load may complete before an earlier store to a different address (store→load reordering) — the only reordering allowed. *Arm64*: loads and stores to different addresses may be reordered freely unless ordered by acquire/release instructions (`ldar`/`stlr`) or barriers (`dmb`). The compiler (Roslyn, the JIT) may also reorder, cache values in registers and hoist loads out of loops.

**.NET memory model.** Ordinary reads/writes of properly aligned primitives up to pointer size are atomic (no tearing), but not ordered. `Volatile.Read` = acquire (later accesses cannot move before it), `Volatile.Write` = release (earlier accesses cannot move after it). The `volatile` field modifier applies the same semantics to every access. `Interlocked.*` operations are atomic and full fences. `Thread.MemoryBarrier()` is a full fence. `lock` entry is acquire, exit is release. Code that is "correct on x86" without these may break on Arm64.

**Locks (Richter ch 29-30).** `lock (obj)` uses the object's monitor (thin lock in the header, inflated to a sync block under contention). .NET 9+ adds `System.Threading.Lock`: a dedicated lock type; with C# 13, `lock (lockObj)` on a `Lock` instance compiles to `Lock.EnterScope()`. `SpinLock` (a mutable struct) spins without blocking: only for very short critical sections, never copied, never with `lock` semantics around blocking calls. Hybrid constructs (`SemaphoreSlim`, `ManualResetEventSlim`, `Monitor`) spin briefly, then block in the kernel.

**Parallel performance.** Amdahl: with parallel fraction $f$ on $p$ cores, $S(p) = \dfrac{1}{(1-f) + f/p}$; parallel efficiency $E(p) = S(p)/p$. Work/span (MIT L7-8): $T_p \ge \max(T_1/p,\ T_\infty)$. Real curves bend earlier because of shared bandwidth, coherence traffic, turbo dropping as more cores wake, and SMT (two logical cores share one physical core's execution units: `Environment.ProcessorCount` counts logical processors). NUMA: memory attached to another socket costs more to reach; allocate and process data on the same node.

**Partitioning.** `Parallel.For(0, n, i => ...)` makes a delegate call per element; for cheap bodies use range partitioning (`Partitioner.Create(0, n, chunk)`) and per-task local state (`localInit` / `localFinally`), merging once per task. `ThreadLocal<T>` gives per-thread state that outlives one loop.

## Common pitfalls

- Padding a counter array but still incrementing through `Interlocked` on each element: correct, but the local-accumulate version is the real fix.
- Using `[StructLayout(Size = 64)]` and assuming each element starts a line: array data is not 64-byte aligned; pad to two lines or use explicit offsets.
- `PaddedLong` with `[FieldOffset(0)]`: slot 0 shares a line with the array's method-table pointer and length, which the bounds check reads every iteration (measured on .NET 10, T = 4: ~2.7x slower than offset 64).
- Measuring scaling on "all cores" = all logical cores, then blaming the code for SMT's flat top.
- `volatile bool _stop` used as a lock substitute for compound state; or a non-volatile flag that the JIT hoists out of a loop so the thread never stops.
- Double-checked locking without `Volatile`/`Lazy<T>`/`LazyInitializer`.
- Locking on `this`, a `Type`, or a string literal; `lock` around `await` (not allowed) or around I/O.
- Copying a `SpinLock` (it is a struct): each copy is a different lock.
- `Parallel.For` on a body of a few nanoseconds: scheduling overhead dominates.

## Code patterns

Padded per-thread slots (stride 128 B, so two slots never share a line or an aligned 128-byte pair; value at offset 64, so its 64-byte line holds only the struct's own padding wherever the struct lands: with offset 0, up to 56 B before the struct (the array header, the previous field of a class) can share the value's line):

```csharp
using System.Runtime.InteropServices;

[StructLayout(LayoutKind.Explicit, Size = 128)]
public struct PaddedLong { [FieldOffset(64)] public long Value; }

var slots = new PaddedLong[Environment.ProcessorCount];
Parallel.For(0, slots.Length, t =>
{
    for (int k = 0; k < 10_000_000; k++) slots[t].Value++;   // no Interlocked: one writer per slot
});
long total = slots.Sum(s => s.Value);
```

Local accumulate, merge once (range partitioning):

```csharp
using System.Collections.Concurrent;

static long ParallelSum(int[] data)
{
    long total = 0;
    Parallel.ForEach(Partitioner.Create(0, data.Length, 1 << 16), () => 0L,
        (range, _, local) =>
        {
            for (int i = range.Item1; i < range.Item2; i++) local += data[i];
            return local;
        },
        local => Interlocked.Add(ref total, local));
    return total;
}
```

Safe publication with release/acquire:

```csharp
private Config? _config;          // written once by the loader thread
private bool _ready;

void Publish(Config c) { _config = c; Volatile.Write(ref _ready, true); }      // release

bool TryGet(out Config? c)
{
    if (Volatile.Read(ref _ready)) { c = _config; return true; }              // acquire
    c = null; return false;
}
```

.NET 9+ lock type:

```csharp
private readonly Lock _gate = new();
private readonly Dictionary<string, int> _counts = new();

void Add(string key)
{
    lock (_gate)                  // C# 13: compiles to _gate.EnterScope()
        _counts[key] = _counts.GetValueOrDefault(key) + 1;
}
```

## Self-check questions

1. Trace the MESI states of one cache line when core A and core B alternately increment two different `long`s stored in it.
2. Why does padding not help a single shared `Interlocked.Increment` counter, and what does?
3. Which reordering does x86-TSO allow, and give a two-thread example (Dekker-style) whose outcome differs under TSO and sequential consistency.
4. What exactly do `Volatile.Read` and `Volatile.Write` forbid the compiler and CPU to do?
5. A loop with $f = 0.95$ runs on 16 cores. What is the Amdahl bound on speedup, and name three effects that make the measured value lower.
6. Why should a scaling plot distinguish physical from logical cores?
7. When is `SpinLock` better than `lock`, and why must it never be stored in a `readonly` field or copied?
8. Why can code with a plain `bool` stop flag work in Debug and hang in Release?
