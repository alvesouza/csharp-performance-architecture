---
quiz: "Class 09 — Garbage Collector Internals and Tuning: concepts"
tags:
  foundations: "Foundations: reachability, roots and what a GC costs"
  heap: "Generations and heap layout"
  collection: "Card table, write barrier and tracing cost"
  tuning: "GC flavours, object lifetime and measurement"
---

## foundations

Q: The deck proves that the mark phase marks exactly the live set $L$, the objects reachable from the root set $R$. Which pair of hypotheses does that proof rest on, and what does each buy?
- Precise roots and edges, so no reference is missed or guessed; a stopped mutator or tracked stores, so no edge changes unseen
- Reference counts on every object, so that cycles are detected; a stopped mutator, so no count changes while the marking runs
- Conservative roots, so anything that looks like a pointer is kept; one single heap, so marking never stops at a generation
- Precise roots, so every garbage object is visited and freed; a finalizer on every type, so no unreachable object is missed
<!-- YW5zOjA= -->
> Safety (only reachable objects are marked) and completeness (every reachable one is) follow by induction from the roots, provided every reference is known precisely (the JIT's GC info) and the graph does not change unseen during marking (suspension, or background GC's tracking of written pages with a final re-mark). Precision is also what makes moving possible: a conservative collector cannot update a value it only guesses is a pointer, so it cannot compact. Tracing needs no reference counts, frees cycles, and never visits garbage.
> Ref: Aula/class-09 deck, "Definitions: heap, objects, references", "Reachability (definition)", "Proposition 1: tracing is safe and complete"; rules/09_gc-internals.md, Key concepts (Phases); Kokosa 2e ch 8 Mark Phase; CS:APP 3e §9.10

Q: A service allocates at rate $a$ bytes/s; a gen0 GC runs each time the gen0 budget $B_0$ has been allocated, and a fraction $s_0$ of those bytes survives and is promoted to gen1. Which expressions give the gen0 GC frequency and the promotion rate, and what drives the cost of each gen0 GC?
- $a/B_0$ GCs/s and $s_0 B_0$ bytes/s; each GC costs in proportion to the $B_0$ bytes it allocated through
- $B_0/a$ GCs/s and $s_0 a$ bytes/s; each GC costs in proportion to the $(1-s_0)B_0$ bytes of garbage freed
- $a/B_0$ GCs/s and $s_0 a$ bytes/s; each GC costs in proportion to the $s_0 B_0$ surviving bytes, plus roots
- $a/B_0$ GCs/s and $(1-s_0)a$ bytes/s; each GC costs in proportion to the $(1-s_0)B_0$ garbage it frees
<!-- YW5zOjI= -->
> Frequency follows allocation: one gen0 GC per $B_0$ bytes, so $a/B_0$ per second, and $s_0 a$ bytes/s are promoted. Cost follows what survives: a gen0 GC marks and copies only the $s_0 B_0$ survivors (plus roots and dirty cards); garbage is never visited. In the deck's worked example, raising survival from 2% to 5% left gen0 at 10 GCs/s but made gen1 and gen2 GCs 2.5 times as frequent.
> Ref: Aula/class-09 deck, "Allocation budget: when a GC happens", "Proposition 2: what a collection costs", "Corollary: why generations pay off", "Worked example 1 (L09 Q4): generational arithmetic — problem"; rules/09_gc-internals.md, Key concepts (Generational hypothesis); Kokosa 2e ch 7 Garbage Collection - Introduction

Q: Which of these is a GC root from which the mark phase starts?
- Every object in gen2, since old objects are assumed live during any ephemeral GC
- Stack slots and registers that the JIT's GC info reports as holding live references
- Every object on the LOH, since large objects are only freed by an explicit Dispose
- Every object whose type has a static constructor, since its type was already loaded
<!-- YW5zOjE= -->
> Roots are stack slots and registers reported by the JIT's GC info at a safe point, statics, GC handles and the f-reachable queue. In Release the JIT collects roots eagerly: a local stops being a root after its last use. Gen2 objects are not all roots: an ephemeral GC does not traverse them, and it finds old-to-young references only through the objects under dirty cards.
> Ref: Aula/class-09 deck, "Roots", "Mark phase: the traversal"; rules/09_gc-internals.md, Key concepts (Phases); Kokosa 2e ch 8 Mark Phase

## heap

Q: In .NET, what happens to an object of at least 85,000 bytes?
- It goes to the LOH, is logically part of gen2, and is not compacted by default
- It goes to gen0 like any object, and is moved to the LOH if it survives one GC
- It goes to the POH, so it is pinned for its whole life and never moved by the GC
- It goes to gen2 directly, and is compacted by every gen1 GC to limit fragmentation
<!-- YW5zOjA= -->
> Objects of 85,000 B or more are allocated on the large object heap, which is collected only by gen2 GCs (so every LOH allocation pushes toward a full GC) and swept, not compacted, unless GCSettings.LargeObjectHeapCompactionMode requests it once. The POH is a separate heap that holds only arrays explicitly allocated as pinned, for long-lived pinned buffers.
> Ref: Aula/class-09 deck, "The .NET heaps: SOH, LOH, POH", "Worked example 3 (L09 Q6): temporary buffers in the LOH", "Misconceptions"; rules/09_gc-internals.md, Key concepts (Heap layout); Kokosa 2e ch 7 Garbage Collection - Introduction

## collection

Q: Code runs oldObject.Field = youngObject, where oldObject is in gen2 and youngObject in gen0. What does the write barrier do?
- It promotes youngObject to gen2 at once, so old objects never point at younger ones
- It copies youngObject next to oldObject, so the reference stays within one region
- It blocks the store until the next gen0 GC, so the card table never goes stale
- It marks the card covering the field, so the next gen0 GC treats it as a root
<!-- YW5zOjM= -->
> Every reference store into a heap object calls a helper (`CORINFO_HELP_ASSIGN_REF`); when the stored reference lies in the ephemeral range it sets the card-table byte covering the destination. An ephemeral GC then scans only the objects under set cards rather than all of gen2. Nothing is promoted or moved by the store; the cost is a call on every reference store.
> Ref: Aula/class-09 deck, "The old-to-young problem: remembered sets", "Card table: granularity", "Write barrier: when it runs"; rules/09_gc-internals.md, Key concepts (Phases); Kokosa 2e ch 5 Memory Partitioning

Q: Why is a struct Node[] with integer index links cheaper for the GC than a List<Node> of a million class instances?
- The struct array is allocated on the stack, so the GC never sees it at all
- The struct array is pinned by the runtime, so the compact phase skips it
- The struct array is one object, and without references it is not traced
- The struct array is placed on the LOH, which is never collected by design
<!-- YW5zOjI= -->
> Tracing cost scales with live objects and references, not bytes: a million class instances are a million objects to mark and a million references to relocate, while a struct array with index links is one object whose reference-free elements the mark phase never looks inside. The deck measured 4 times fewer bytes but over 130 times less full-GC time. Such an array does live on the heap (the LOH, here), and the LOH is collected by gen2 GCs.
> Ref: Aula/class-09 deck, "Motivation 2: same data, two layouts, two orders of magnitude", "Worked example 5: answer and interpretation"; rules/09_gc-internals.md, Key concepts (Tracing cost scales with references, not bytes); Kokosa 2e ch 8 Mark Phase

## tuning

Q: A service in a 2-core container is switched to Server GC and its memory footprint grows. What does the class point to?
- Server GC shares one heap among all cores, so it needs a larger budget to avoid contention
- Server GC uses a heap per logical core with larger budgets; DATAS adapts heap count to the app
- Server GC disables the cgroup memory limit, so GCHeapHardLimit must be set to restore it
- Server GC turns background GC off, so gen2 work piles up until a blocking full GC runs
<!-- YW5zOjE= -->
> Server GC gives one heap and one GC thread per logical core by default, with larger budgets: more throughput, more memory. DATAS, the default with Server GC since .NET 9, adapts the number of heaps and the gen0 budget to the application's size. Workstation GC is the one-heap flavour, and the GC sizes itself from the container limit (default hard limit 75% of it).
> Ref: Aula/class-09 deck, "GC flavours: Workstation, Server, DATAS", "DATAS: Dynamic Adaptation To Application Sizes", "Pitfall 3: finalizers and flavours"; rules/09_gc-internals.md, Key concepts (Flavours) and Common pitfalls; Kokosa 2e ch 11 GC Flavors and Settings

Q: A service shows few gen0 GCs but frequent, costly gen2 GCs. Which cause and remedy match the mid-life crisis described in class?
- Objects die in gen0 too quickly; keep them alive longer so the GC can batch them in gen2
- The LOH is compacted every gen0 GC; call GC.Collect after each request to reset its state
- Objects live just long enough to reach gen2, then die; shorten their life or make them permanent
- The card table is too small; raise HeapHardLimit so that gen2 regions hold fewer references
<!-- YW5zOjI= -->
> Mid-life crisis: per-request objects kept across awaits, sliding-expiry caches or large batches survive into gen2 and then die there, so they are copied twice and freed by an expensive full GC. In the deck's diagnosis, gen2 grew by exactly what gen1 promoted (90 MB between gen2 GCs) and the heap saw-tooth matched it. Make them die young, make them permanent (preallocated value-type slots, reuse), or keep them in arrays the GC need not trace; GC.Collect makes things worse by promoting survivors.
> Ref: Aula/class-09 deck, "Worked example 6 (L09 Q9): diagnosing Motivation 1", "The mid-life crisis and its remedies"; rules/09_gc-internals.md, Key concepts (Mid-life crisis) and Common pitfalls; Kokosa 2e ch 10 Sweep and Compact

Q: What does a finalizer cost, and how does the class say to remove that cost?
- Finalizable objects are pinned until Finalize runs; calling GC.KeepAlive releases the pin
- Finalizers run inside the GC pause; moving cleanup to a static constructor avoids the delay
- Finalizable objects go straight to gen2; using a WeakReference to them moves them to gen0
- Finalizable objects survive an extra GC with their graph; Dispose plus GC.SuppressFinalize
<!-- YW5zOjM= -->
> A finalizable object is registered at allocation; at the GC that finds it unreachable it moves to the f-reachable queue (a root), so it survives and is promoted with its whole graph while the single finalizer thread runs Finalize, and only a later GC frees it. Dispose calling GC.SuppressFinalize removes the registration, so the object dies at the first GC (observed: Count = 0). Finalizers run on the finalizer thread, not inside the pause.
> Ref: Aula/class-09 deck, "Finalization internals", "Worked example 4: steps and observed answer", "Disposal: keep finalization off the common path"; rules/09_gc-internals.md, Key concepts (Lifetime); Kokosa 2e ch 12 Object Lifetime

Q: A team wants to know whether the GC is a problem for a service and, if so, why. Which sequence of tools and readings does the class prescribe?
- Counters first for % time in GC, gen counts and allocation rate; then a GC trace in GCStats for trigger reasons, promoted bytes and pauses
- A gc-verbose trace first, since counters mislead; then the mean pause per GC from GCStats, since the mean is what tail latency depends on
- Heap size first, since a large heap is the GC problem; then GC.Collect between requests, where the heap drop measures the garbage saved
- BenchmarkDotNet on the whole service first, since Allocated is exact; then a Debug build under the debugger to see each object's lifetime
<!-- YW5zOjA= -->
> Counters are cheap and live, and their rates and ratios over a steady window answer "is the GC a problem?"; they cannot say why, which is what a trace is for: per-GC generation, trigger reason (Induced, AllocLarge), promoted bytes and pause time. Pauses are a distribution, so report p50/p95/p99 and max, not the mean. Heap size is memory, not cost, and Debug builds extend lifetimes to scope end.
> Ref: Aula/class-09 deck, "Measuring the GC from outside: the tool chain", "Reading dotnet-counters (System.Runtime)", "Reading a GC trace: PerfView GCStats", "Statistics: how to compare two GC configurations"; rules/09_gc-internals.md, Key concepts (Measuring); Kokosa 2e ch 7 Garbage Collection - Introduction
