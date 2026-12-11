---
id: memory-management
title: Memory management
tier: 2
applyTo: "**/*.{c,h,cpp,hpp,cc,cxx,rs,cs}, **/*{Allocator,Pool,Arena,Buffer,Cache}*"
skills: [plan-guard, langpack]
owner: repo-owner
---

`memory-safety.md` is about correctness — not corrupting memory. This pack is about
*cost*: allocation, layout, lifetime, and collection.

## Non-negotiable

1. **Every allocation on a hot path is deliberate and justified by a measurement.**
   Allocation is cheap; the collection, cache pollution, and fragmentation it causes
   are not.
   *Check:* allocation-rate counters in the benchmark (`BenchmarkDotNet`
   `[MemoryDiagnoser]`, `heaptrack`, `dhat`).

2. **Know which allocator you are on and do not mix them.** `malloc`/`free`,
   `new`/`delete`, arena, and pool allocations are not interchangeable; freeing across
   an allocator boundary corrupts the heap.
   *Why:* the corruption surfaces far from the cause, usually in unrelated code.

3. **Lifetime is documented at every ownership transfer**, especially across FFI and
   module boundaries: who allocates, who frees, and how long the memory stays valid.

4. **Growth is bounded.** Caches, buffers, connection pools, and memoization tables have
   a maximum size and an eviction policy.
   *Why:* an unbounded cache is a memory leak with a business justification attached.

5. **Measure with the right tool before concluding.** Working set, private bytes, heap
   size, and GC-committed are different numbers answering different questions.
   *Check:* state which metric moved, on which run, under which load.

## Prefer

6. **Stack and value types for short-lived data.** `stackalloc`, `struct`, `Span<T>`,
   fixed-size arrays. What never reaches the heap never needs collecting.

7. **Arenas / region allocation for batches sharing a lifetime.** One reset frees
   everything, there are no per-object free paths to leak, and allocation becomes a
   pointer bump.
   *Why:* the dominant cost of many small allocations is bookkeeping, not the memory.

8. **Pooling for expensive, reusable buffers**: `ArrayPool<T>`, `RecyclableMemoryStream`,
   object pools for large short-lived arrays. Return in a `finally`, and clear if the
   buffer held anything sensitive.

9. **Struct-of-arrays over array-of-structs for bulk numeric work.** Only the fields the
   loop touches enter cache. See `computer-architecture#7`.

10. **Pre-size collections when the count is known.** `new List<T>(n)`,
    `reserve(n)`, `Vec::with_capacity(n)`. Growth is repeated allocate-copy-free, and
    it invalidates every outstanding reference.

11. **.NET specifics** — allocations ≥ 85,000 bytes go to the Large Object Heap, which
    historically is not compacted and fragments; prefer pooled buffers over large
    arrays. Understand generational collection: gen-0 collection is cheap, and objects
    surviving to gen-2 because of a stray long-lived reference are what make it
    expensive. Watch for pinning (`fixed`, `GCHandle`) fragmenting the heap.

12. **Rust/C++ specifics** — move rather than clone; `Cow` when ownership is
    conditional; `Box<[T]>` over `Vec<T>` once size is final; `SmallVec`/SSO for
    collections that are usually tiny.

13. **Weak references for caches that must not extend lifetime**, and explicit
    unsubscription from events. In .NET and JS alike, an event handler holding a
    reference to a dead object is the classic managed "leak".

14. **Release memory back when a burst ends** if the runtime supports it
    (`GC.Collect(…, Compacting)` after a genuinely exceptional spike, `malloc_trim`,
    `jemalloc` decay). Rare and deliberate — not routine.

## Avoid

15. Calling the garbage collector to fix a problem. It is a symptom fix, it pauses the
    process, and it usually makes throughput worse. The exception is a documented,
    measured post-burst reclaim.

16. Finalizers/destructors for resource cleanup. They run late, on another thread, in
    an unspecified order, and can resurrect objects. Use `IDisposable`/RAII.

17. Boxing in hot loops — `object` parameters, non-generic collections, LINQ over value
    types in tight paths, string interpolation in disabled log calls.

18. Large object graphs where a flat buffer works. Pointer chasing is a cache miss per
    hop, and a miss costs ~200× an L1 hit.

19. `string` concatenation in loops, and holding substrings of large strings alive
    (in some runtimes a substring retains the parent's buffer).

20. Memory-mapping a file and assuming it is free. Page faults are I/O, and the pages
    count against the working set.

21. Reasoning about a leak from process RSS alone. Use a heap profiler and compare two
    snapshots — RSS conflates fragmentation, the allocator's free lists, and real
    growth.
