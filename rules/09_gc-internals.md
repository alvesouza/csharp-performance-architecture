# Unit 09 - Garbage collector internals and tuning

> **Class** - 09 (deck: Aula/class-09/class-09-gc-internals.pdf; lab: Labs/lab-09-gc-internals/)
> **Main book** - Kokosa 2e ch 7 Garbage Collection - Introduction, ch 8 Mark Phase, ch 9 Plan Phase, ch 10 Sweep and Compact, ch 11 GC Flavors and Settings, ch 12 Object Lifetime, ch 15 Programmatical APIs
> **Other refs** - Richter 4e ch 21 The Managed Heap and Garbage Collection; Watson 2e ch 2 Memory Management; Albahari ch 12 Disposal and Garbage Collection; Akinshin, *Pro .NET Benchmarking* (2019) Ch. 8 (Memory-Bound Benchmarks, section Garbage Collector: GC modes, large object heaps, finalization); MS Learn *Fundamentals of garbage collection* <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals>, *Workstation and server GC* <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/workstation-server-gc>, *GC runtime config* <https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector>; Maoni Stephens *mem-doc* <https://github.com/Maoni0/mem-doc>; BOTR `garbage-collection.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>
> **Model course** - CMU 15-213 L14 (Dynamic Memory Allocation: Advanced; CS:APP 9.10 Garbage Collection)

---

## Learning goals

- Describe the .NET heap layout (gen0/1/2, LOH, POH, regions) and where each object lands.
- Walk through one collection: suspension, mark from roots, plan, sweep or compact, relocate, resume.
- Explain card tables and the write barrier, and why storing young references into old objects costs time.
- Choose between Workstation, Server and DATAS, concurrent/background GC, and container limits, from a measured profile.
- Diagnose "% time in GC", gen2 frequency and pause times with `dotnet-counters`, `dotnet-trace` and PerfView GCStats, and fix them with layout and lifetime changes.

## Key concepts

**Generational hypothesis.** Most objects die young; objects that survive tend to live long. Collect the young part often and cheaply, the old part rarely. A gen0 GC collects gen0; gen1 collects gen0+1; gen2 is a full GC. Survivors are promoted one generation.

**Heap layout.** Small objects (SOH) in gen0/1/2. Objects of at least **85,000 bytes** go to the **LOH**, which is logically gen2: collected only by gen2 GCs and not compacted by default (`GCSettings.LargeObjectHeapCompactionMode` can request it once). The **POH** (pinned object heap, .NET 5+) holds arrays allocated with `GC.AllocateArray<T>(n, pinned: true)`, so long-lived pinned buffers do not fragment the SOH. Since **.NET 7 the heap is organized in regions** (Kokosa ch 5) instead of a few large segments: memory moves between generations a region at a time, and empty regions are decommitted.

**Phases (Kokosa ch 8-10).**
- *Mark*: from **roots** (stack slots and registers reported by the JIT's GC info, statics, GC handles, the finalization queue), set a mark bit on every reachable object. For an ephemeral GC, references from older generations into younger ones are found through the **card table**, not by scanning gen2.
- *Plan*: decide per region/plug whether compacting pays off; compute new addresses (plugs = runs of live objects, gaps = dead space).
- *Sweep* (turn gaps into free-list space) or *Compact* (slide plugs, update every reference). Compaction restores locality and bump allocation but costs copying.
- **Write barrier**: every reference store into a heap object runs a small helper that marks the card covering the destination when the stored reference points into a younger generation. Reference-heavy, mutation-heavy code pays this on every store.

**Flavours (Kokosa ch 11).**
- *Workstation*: one heap, GC on the triggering thread. *Server*: one heap and one GC thread per logical core (by default), larger budgets, higher throughput and memory.
- *Background GC* (default on): gen2 marking runs concurrently with the application; gen0/1 GCs can still happen during it. Pauses shrink, total CPU work grows.
- *DATAS* (Dynamic Adaptation To Application Sizes): enabled by default with Server GC since .NET 9; starts with few heaps and adapts heap count and budgets to the live data size, trading some throughput for a much smaller footprint.
- *Containers*: the GC respects the cgroup memory limit; `GCHeapHardLimit` / `GCHeapHardLimitPercent` set an explicit cap. `GCConserveMemory` trades CPU for less fragmentation.

**Lifetime (Kokosa ch 12).** Finalizable objects are registered at allocation, survive at least one extra GC (the finalizer thread runs `Finalize`), and drag their whole graph along: implement `IDisposable` and call `GC.SuppressFinalize`. `GC.KeepAlive` extends liveness to a program point; weak references and `ConditionalWeakTable` have a per-collection cost.

**Mid-life crisis.** Objects that live just long enough to be promoted to gen2 (caches with sliding expiry, per-request buffers kept across awaits, large batches) and then die cause expensive gen2 GCs. Remedies: make them die in gen0 (shorter lifetime), or make them truly permanent (pool, preallocate), or store them as value-type arrays the GC does not have to trace.

**Tracing cost scales with references, not bytes.** A `List<Node>` of a million objects is a million objects to mark; a `struct Node[]` with index links is one object. Arrays of unmanaged structs (no references) are skipped by the mark phase.

**Tuning knobs (runtime config / env var).** `System.GC.Server` (`DOTNET_gcServer`), `System.GC.Concurrent`, `System.GC.DynamicAdaptationMode` (DATAS on/off), `System.GC.HeapHardLimit`, `System.GC.HeapCount`, `System.GC.ConserveMemory`, `System.GC.RetainVM`. APIs: `GCSettings.LatencyMode` (`SustainedLowLatency`), `GC.TryStartNoGCRegion(size)`, `GC.AllocateUninitializedArray<T>` (skips zeroing for large arrays), `GC.GetGCMemoryInfo()`, `GC.CollectionCount(gen)`.

**Measuring.** `dotnet-counters monitor -n <proc> --counters System.Runtime` (GC heap size, % time in GC, gen0/1/2 counts, allocation rate); `dotnet-trace collect --profile gc-verbose` (or `gc-collect`) and PerfView's GCStats view for per-GC pause, generation, reason, promoted bytes. Report pause percentiles, not averages.

## Common pitfalls

- Calling `GC.Collect()` to "clean up": it promotes survivors, wrecks the GC's tuning and adds a full blocking GC.
- Allocating many 85,000+ B temporary buffers: each lands in the LOH and only a gen2 GC frees it; pool them.
- Pinning many short-lived buffers in the SOH with `fixed`/`GCHandle.Alloc(Pinned)` for async I/O: fragments gen0. Use the POH for long-lived pinned buffers.
- Finalizers on types that are created per request.
- Switching to Server GC on a container with 1-2 cores or many processes per node without measuring footprint (DATAS exists for this reason).
- Judging GC health by heap size alone; the cost is in % time in GC and pause durations.
- Large reference-rich caches in gen2: every gen2 GC marks them, and every store into them hits the write barrier and card table.
- Reading GC counters from a Debug build or under the debugger (lifetimes are extended for debugging).

## Code patterns

Long-lived pinned buffer on the POH, uninitialized large scratch:

```csharp
byte[] ioBuffer = GC.AllocateArray<byte>(1 << 20, pinned: true);   // POH, never moves
double[] scratch = GC.AllocateUninitializedArray<double>(1 << 20);  // skips zeroing: overwrite before reading
```

Reference-free layout the mark phase skips (vs. a graph of objects):

```csharp
// One object to trace instead of N.
public struct Node { public int Next; public float Weight; }   // links are indices, not references
Node[] nodes = new Node[1_000_000];
```

Dispose pattern that keeps finalization off the common path:

```csharp
public sealed unsafe class NativeBuffer : IDisposable
{
    private void* _ptr = System.Runtime.InteropServices.NativeMemory.Alloc(4096);
    public void Dispose() { Free(); GC.SuppressFinalize(this); }
    ~NativeBuffer() => Free();
    private void Free() { System.Runtime.InteropServices.NativeMemory.Free(_ptr); _ptr = null; }   // Free(null) is a no-op
}
```

Latency-critical section and GC observation:

```csharp
if (GC.TryStartNoGCRegion(64 * 1024 * 1024))
{
    try { RunTradingBurst(); }
    finally { if (GCSettings.LatencyMode == GCLatencyMode.NoGCRegion) GC.EndNoGCRegion(); }
}

var info = GC.GetGCMemoryInfo();
Console.WriteLine($"pause% {info.PauseTimePercentage}, heap {info.HeapSizeBytes:N0} B, gen2 {GC.CollectionCount(2)}");
```

Runtime configuration in the project file (each change is a lab variant, measured separately):

```xml
<PropertyGroup>
  <ServerGarbageCollection>true</ServerGarbageCollection>
  <ConcurrentGarbageCollection>true</ConcurrentGarbageCollection>
  <!-- DATAS is the default with Server GC on .NET 9+; 0 turns it off for comparison. -->
</PropertyGroup>
<ItemGroup>
  <RuntimeHostConfigurationOption Include="System.GC.DynamicAdaptationMode" Value="0" />
</ItemGroup>
```

## Self-check questions

1. List the GC roots and explain how the JIT tells the GC which stack slots hold live references.
2. Why does an ephemeral GC need the card table, and what does the write barrier do on `oldObject.Field = youngObject`?
3. A service shows few gen0 GCs but frequent gen2 GCs. Name two causes and the trace evidence for each.
4. When is sweeping preferred over compacting, and what does the plan phase compute to decide?
5. Compare Workstation, Server and Server+DATAS on throughput, pause, and working set; which would you pick for a 2-core container?
6. Why is a `struct[]` with index links cheaper for the GC than the equivalent object graph?
7. What does a finalizer cost, in GCs survived and in work, and how does `GC.SuppressFinalize` remove it?
8. When does `GC.AllocateArray(pinned: true)` beat `fixed`, and when is it the wrong tool?
