---
quiz: "Class 09 — Garbage Collector Internals and Tuning: concepts"
tags:
  heap: "Generations and heap layout"
  collection: "Phases, roots, card table and write barrier"
  tuning: "GC flavours, object lifetime and tuning"
---

## heap

Q: What does the generational hypothesis behind the .NET GC state?
- Large objects die young while small ones live long, so large objects are collected most often
- Objects allocated by the same thread tend to die together, so heaps are split per thread
- Most objects die young and survivors tend to live long, so the young part is collected often
- Objects referenced from the stack never die, so only heap-to-heap references need tracing
<!-- YW5zOjI= -->
> Most objects die young; those that survive tend to live long. So the GC collects the young generation often and cheaply and the old one rarely, promoting survivors one generation at a time. The per-thread reading confuses the allocation context, which is per thread, with the collection policy, which is per generation.
> Ref: rules/09_gc-internals.md, Key concepts (Generational hypothesis); Kokosa 2e ch 7 Garbage Collection - Introduction

Q: In .NET, what happens to an object of at least 85,000 bytes?
- It goes to the LOH, is logically part of gen2, and is not compacted by default
- It goes to gen0 like any object, and is moved to the LOH if it survives one GC
- It goes to the POH, so it is pinned for its whole life and never moved by the GC
- It goes to gen2 directly, and is compacted by every gen1 GC to limit fragmentation
<!-- YW5zOjA= -->
> Objects of 85,000 B or more are allocated on the large object heap, which is collected only by gen2 GCs and not compacted unless GCSettings.LargeObjectHeapCompactionMode requests it once. The POH is a separate heap that holds only arrays explicitly allocated as pinned.
> Ref: rules/09_gc-internals.md, Key concepts (Heap layout); Kokosa 2e ch 7 Garbage Collection - Introduction

Q: An I/O server keeps a set of buffers pinned for its whole lifetime. Why allocate them with GC.AllocateArray<T>(n, pinned: true)?
- Pinned arrays are skipped by the mark phase, so they cost nothing at each gen2 collection
- Pinned arrays are placed on the LOH, which is never collected, so the buffers cannot leak
- Pinned arrays bypass the write barrier, so storing references into them becomes cheaper
- Pinned arrays go to the POH, so long-lived pins do not fragment the small object heap
<!-- YW5zOjM= -->
> The pinned object heap exists so that long-lived pinned buffers sit apart from the SOH, where a pinned object would block compaction around it and fragment gen0. Being pinned says nothing about tracing cost: what the mark phase skips is arrays of unmanaged structs, which hold no references.
> Ref: rules/09_gc-internals.md, Key concepts (Heap layout) and Common pitfalls; Kokosa 2e ch 7 Garbage Collection - Introduction

## collection

Q: Which of these is a GC root from which the mark phase starts?
- Every object in gen2, since old objects are assumed live during any ephemeral GC
- Stack slots and registers that the JIT's GC info reports as holding live references
- Every object on the LOH, since large objects are only freed by an explicit Dispose
- Every object whose type has a static constructor, since its type was already loaded
<!-- YW5zOjE= -->
> Roots are stack slots and registers reported by the JIT's GC info, statics, GC handles and the finalization queue. Gen2 objects are not roots: an ephemeral GC finds old-to-young references through the card table instead of scanning or trusting all of gen2.
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Kokosa 2e ch 8 Mark Phase

Q: Code runs oldObject.Field = youngObject, where oldObject is in gen2 and youngObject in gen0. What does the write barrier do?
- It promotes youngObject to gen2 at once, so old objects never point at younger ones
- It copies youngObject next to oldObject, so the reference stays within one region
- It blocks the store until the next gen0 GC, so the card table never goes stale
- It marks the card covering the field, so the next gen0 GC treats it as a root
<!-- YW5zOjM= -->
> Every reference store into a heap object runs a small helper; when the stored reference points into a younger generation it marks the card covering the destination. An ephemeral GC then scans only marked cards rather than all of gen2. Nothing is promoted or moved by the store; the cost is a little extra work on every reference store.
> Ref: rules/09_gc-internals.md, Key concepts (Phases, write barrier); Kokosa 2e ch 8 Mark Phase

Q: Why is a struct Node[] with integer index links cheaper for the GC than a List<Node> of a million class instances?
- The struct array is allocated on the stack, so the GC never sees it at all
- The struct array is pinned by the runtime, so the compact phase skips it
- The struct array is one object, and without references it is not traced
- The struct array is placed on the LOH, which is never collected by design
<!-- YW5zOjI= -->
> Tracing cost scales with the number of references, not bytes: a million class instances are a million objects to mark, while a struct array with index links is one object, and an array of unmanaged structs is skipped by the mark phase. Such an array does live on the heap; it is just cheap to scan.
> Ref: rules/09_gc-internals.md, Key concepts (Tracing cost scales with references, not bytes); Kokosa 2e ch 8 Mark Phase

## tuning

Q: What does background GC, which is on by default, change?
- Gen2 marking runs alongside the application, so pauses shrink while total GC work grows
- Gen0 collections move to a dedicated thread, so allocating threads never pause at all
- Gen2 collections are postponed until the process is idle, so no full GC runs under load
- Every collection runs on a low-priority thread, so GC work never competes with the app
<!-- YW5zOjA= -->
> Background GC runs gen2 marking concurrently with the application, and gen0/1 GCs can still happen during it. It trades more total CPU work for shorter pauses. It does not make ephemeral GCs pause-free, and it does not defer full GCs until idle time.
> Ref: rules/09_gc-internals.md, Key concepts (Flavours); Kokosa 2e ch 11 GC Flavors and Settings

Q: A service in a 2-core container is switched to Server GC and its memory footprint grows. What does the class point to?
- Server GC shares one heap among all cores, so it needs a larger budget to avoid contention
- Server GC uses a heap per logical core with larger budgets; DATAS adapts heap count to live data
- Server GC disables the cgroup memory limit, so GCHeapHardLimit must be set to restore it
- Server GC turns background GC off, so gen2 work piles up until a blocking full GC runs
<!-- YW5zOjE= -->
> Server GC gives one heap and one GC thread per logical core by default, with larger budgets: more throughput, more memory. DATAS, on by default with Server GC since .NET 9, starts with few heaps and adapts heap count and budgets to the live data size. Workstation GC is the one-heap flavour, and the GC respects the cgroup limit.
> Ref: rules/09_gc-internals.md, Key concepts (Flavours) and Common pitfalls; Kokosa 2e ch 11 GC Flavors and Settings

Q: A service shows few gen0 GCs but frequent, costly gen2 GCs. Which cause and remedy match the mid-life crisis described in class?
- Objects die in gen0 too quickly; keep them alive longer so the GC can batch them in gen2
- The LOH is compacted every gen0 GC; call GC.Collect after each request to reset its state
- Objects live just long enough to reach gen2, then die; shorten their life or make them permanent
- The card table is too small; raise HeapHardLimit so that gen2 regions hold fewer references
<!-- YW5zOjI= -->
> Mid-life crisis: per-request buffers kept across awaits, sliding-expiry caches or large batches survive into gen2 and then die, forcing expensive gen2 GCs. Make them die in gen0, make them truly permanent with pools or preallocation, or store them as value-type arrays the GC need not trace. GC.Collect makes things worse by promoting survivors.
> Ref: rules/09_gc-internals.md, Key concepts (Mid-life crisis) and Common pitfalls; Kokosa 2e ch 12 Object Lifetime

Q: What does a finalizer cost, and how does the class say to remove that cost?
- Finalizable objects are pinned until Finalize runs; calling GC.KeepAlive releases the pin
- Finalizers run inside the GC pause; moving cleanup to a static constructor avoids the delay
- Finalizable objects go straight to gen2; using a WeakReference to them moves them to gen0
- Finalizable objects survive an extra GC with their graph; Dispose plus GC.SuppressFinalize
<!-- YW5zOjM= -->
> A finalizable object is registered at allocation, survives at least one extra GC while the finalizer thread runs Finalize, and drags its whole graph along. Implementing IDisposable and calling GC.SuppressFinalize in Dispose removes it from finalization. Finalizers run on the finalizer thread, not inside the pause, and GC.KeepAlive only extends liveness to a program point.
> Ref: rules/09_gc-internals.md, Key concepts (Lifetime); Kokosa 2e ch 12 Object Lifetime
