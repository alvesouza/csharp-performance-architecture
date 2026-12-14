---
quiz: "Class 08 — Virtual Memory, Allocators and Allocation-free C#: concepts"
tags:
  foundations: "Foundations: reserve/commit/resident, multi-level tables, the cost of new"
  translation: "Pages, TLB and address translation"
  allocators: "Allocators and the .NET allocation context"
  alloc-free: "Allocation-free toolkit"
---

## foundations

Q: A program runs `new byte[1 << 30]` (1 GiB), then writes one byte per 4 KiB page over the whole array twice, reading `Environment.WorkingSet` between steps. Which pattern of working-set changes does the reserve/commit/resident model predict?
- About +1 GiB at the `new`, since the runtime zero-fills the whole array before returning it, then nothing on either pass
- About 0 at the `new`, about +1 GiB on the first pass as each page faults in, and about 0 on the second pass
- About 0 at the `new` and on the first pass, then about +1 GiB on the second pass, when the dirty pages are written back
- About 4 KiB at the `new` and 4 KiB per pass, since only the page holding the array header is ever mapped to a frame
<!-- YW5zOjE= -->
> The array is a valid, zero-filled object, but its pages are not resident until touched: the first write to each page faults, the kernel zero-fills a frame and maps it. The deck measured 0 MiB at the `new`, +1028 MiB on the first pass (262,144 first touches) and 0 MiB on the second pass, which touched pages already resident. Zero-filling happens per page at the fault, not up front by the runtime.
> Ref: Aula/class-08 deck, "Motivation 2: allocating 1 GiB costs (almost) nothing — until you touch it", "Definition 4: reserve, commit, resident", "Page faults and demand paging"; rules/08_virtual-memory-allocation.md, Key concepts (Reserve, commit, touch); CS:APP 3e §9.3

Q: A machine has $n$-bit virtual addresses, pages of $P = 2^p$ bytes and page-table entries of $e$ bytes, and every table at every level fills exactly one page. Assuming the division is exact, how many levels $k$ does the page table need?
- $k = (n-p)/\log_2(P/e)$, since a one-page table holds $P/e$ entries and so each level consumes $\log_2(P/e)$ VPN bits
- $k = n/\log_2(P/e)$, since a one-page table holds $P/e$ entries and every address bit has to pass through some level
- $k = (n-p)/\log_2 P$, since a one-page table holds $P$ one-byte entries and so each level consumes $\log_2 P$ VPN bits
- $k = (n-p)\,e/P$, since a one-page table holds $P/e$ entries and the $n-p$ VPN bits are shared equally among them
<!-- YW5zOjA= -->
> The $p$ offset bits are never translated, so only the $n-p$ VPN bits are indexed. A table that fills one page has $P/e$ entries, which takes $\log_2(P/e)$ index bits; $k$ levels cover $p + k\log_2(P/e)$ bits. On x86-64, $(48-12)/9 = 4$ levels; with 39-bit addresses, 3 levels. Forgetting the offset or the entry size gives the distractors.
> Ref: Aula/class-08 deck, "Proposition 2: bits per level of a multi-level table", "In-class exercise 1: page tables"; rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); CS:APP 3e §9.6.3

Q: A hot loop allocates many short-lived objects, yet a profiler shows little time at the new sites. Where does the cost of these allocations mostly appear?
- In the free-list search done on each new, which the profiler folds into the caller's frame
- In GC time and cache misses later, as memory is zeroed, collected and survivors promoted
- In boundary-tag coalescing done when each object goes out of scope at the loop's end
- In page-table walks, since each new object needs its own freshly mapped virtual page
<!-- YW5zOjE= -->
> Allocation is cheap at the call site because it is a bump; the bill (zeroing, collection, promotion, and fresh cache lines filled with short-lived garbage) arrives later and shows up as GC time. "Allocation is cheap" is true per call and false per byte, which is why `[MemoryDiagnoser]` reports bytes. .NET does not search a free list on the fast path, and managed objects are not freed one by one at scope exit.
> Ref: Aula/class-08 deck, "Motivation 1: the three costs of one new", "The full cost of a managed allocation"; rules/08_virtual-memory-allocation.md, Key concepts (Bump allocation in .NET); Kokosa 2e ch 6 Memory Allocation

## translation

Q: A loop makes random accesses over a large array whose cache lines mostly hit in L2, yet it still pays many translation misses. Which explanation and remedy fit?
- The array exceeds the L1 cache; shrinking each element so more lines fit in L1 removes the misses
- Each access causes a major page fault; prefetching the file from disk ahead of the loop removes them
- The page table has too many levels; switching CR3 to a flatter table at startup removes the misses
- The array spans more pages than the TLB can map; 2 MiB pages raise the reach of each TLB entry
<!-- YW5zOjM= -->
> TLB reach is entries × page size; a data set larger than the reach pays translation misses even when the data itself is cached. Large pages multiply the reach per entry by 512 (2 MiB / 4 KiB). Shrinking elements helps data-cache misses, not translation misses, and the four-level table is fixed by the architecture.
> Ref: Aula/class-08 deck, "Definition 3: the TLB and its reach", "Worked example 3 (list L08 Q8): TLB reach with large pages"; rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); CS:APP 3e §9.6

Q: A .NET service shows a very large virtual size in a process monitor. What should you conclude?
- Little by itself: the GC reserves a big address range up front, so watch working set and GC heap size
- It is leaking: virtual size counts committed pages, so the heap holds memory it no longer uses
- It is paging heavily: virtual size counts pages swapped out, so the working set must be tiny
- It is fragmented: virtual size counts free gaps between objects, so a compacting GC will shrink it
<!-- YW5zOjA= -->
> Reserving only claims addresses; commit charges backing store and first touch makes pages resident. The GC reserves a large range on purpose, so virtual size is meaningless as a footprint metric. The leak reading confuses reserved with committed memory, which is a different number (private bytes / commit).
> Ref: Aula/class-08 deck, "Empirical side 4: memory numbers, page faults and TLB counters", "In-class exercise 5: diagnose the memory report", "Pitfalls 3: reading memory and results"; rules/08_virtual-memory-allocation.md, Key concepts (Reserve, commit, touch) and Common pitfalls; Kokosa 2e ch 2 Low-Level Memory Management

## allocators

Q: In a malloc-style allocator, what is external fragmentation?
- Header and padding bytes inside an allocated block that the payload itself does not use
- The allocator reserves more address space than it commits, so virtual size exceeds use
- Enough free memory exists in total, but no single free block is large enough for the request
- Live blocks are spread over many pages, so each access needs a separate TLB translation
<!-- YW5zOjI= -->
> External fragmentation is free memory split into pieces too small for the request, even though the sum would suffice; it depends on the future request pattern, so it is measured, not computed. Padding and headers inside a block are internal fragmentation, the most common mix-up; coalescing (made O(1) by boundary tags) and segregated size classes are the usual remedies for the external kind.
> Ref: Aula/class-08 deck, "Definition 5: an allocator and its two goals (CS:APP §9.9.3)", "Fragmentation, precisely"; rules/08_virtual-memory-allocation.md, Key concepts (Allocator design); CS:APP 3e §9.9

Q: What does the .NET allocation fast path do when a thread allocates a small object?
- Advances the thread's alloc_ptr by the object size and checks the result against alloc_limit
- Searches a segregated free list for the smallest block that fits, then splits off the rest
- Takes a global heap lock, bumps one shared pointer, then zeroes the object's fields in place
- Asks the OS to commit a fresh page per object, so every object starts on zeroed memory
<!-- YW5zOjA= -->
> Each thread owns an allocation context inside gen0; allocation is a pointer bump plus a limit check, with no search and no lock, over memory that was pre-zeroed. In the JIT output it is a call to `CORINFO_HELP_NEWSFAST` with the MethodTable pointer. Only when alloc_ptr passes alloc_limit does the slow path fetch a new allocation quantum or trigger a GC. The free-list search is the classic malloc design the bump allocator replaces.
> Ref: Aula/class-08 deck, "The .NET allocation context: a bump allocator per thread", "The allocation in the machine code"; rules/08_virtual-memory-allocation.md, Key concepts (Bump allocation in .NET); Kokosa 2e ch 6 Memory Allocation

## alloc-free

Q: Why can a Span<T> not be stored in a class field or kept alive across an await?
- It wraps an unmanaged pointer the GC cannot track, so storing it would leak memory
- It is a reference type with a finalizer, so storing it would delay its collection
- It holds a lock on the underlying array, so keeping it would block other threads
- It is a ref struct that may point into the stack, so the compiler keeps it on the stack
<!-- YW5zOjM= -->
> Span<T> is a (reference, length) pair declared as a ref struct: it may point into a stack frame, so it must not outlive that frame on the heap. That rules out class fields, boxing, lambda capture and crossing an await; across an await you hold a Memory<T> (for example from a MemoryPool owner) and take .Span between awaits. It is not an untracked pointer: the GC does track and update the reference inside it.
> Ref: Aula/class-08 deck, "Why Span<T> must stay on the stack (ref struct)", "Across await: Memory<T> and MemoryPool<T>"; rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit); Kokosa 2e ch 14 Advanced Techniques

Q: A method needs a temporary char buffer whose size depends on the input. Which shape does the class recommend?
- Stackalloc exactly the input length on every call, since stack memory is free and needs no cleanup
- Stackalloc a fresh buffer inside the loop body, so each iteration gets its own scratch space
- Stackalloc up to a small constant bound, else rent from ArrayPool and return it in finally
- Always rent from ArrayPool and keep the array in a static field, so later calls skip renting
<!-- YW5zOjI= -->
> The canonical BCL shape uses stackalloc only below a small constant bound and falls back to the pool above it, returning the rented array in a finally block. Sizing stackalloc by input, or placing it in a loop, can overflow the stack, and a stack overflow kills the process: it cannot be caught.
> Ref: Aula/class-08 deck, "stackalloc with a pooled fallback", "Pitfalls 1: hidden and unbounded"; rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit), Common pitfalls and Code patterns; Kokosa 2e ch 14 Advanced Techniques

Q: ArrayPool<byte>.Shared.Rent(1000) returned an array of length 1024, and the code then processes buffer.Length bytes. What goes wrong?
- The pool throws once the code writes past index 999, because the extra slots are read-only
- The extra slots may hold a previous renter's data, which is processed as if it were input
- The pool zeroes the array on return, so the last 24 slots are lost for the next renter
- The runtime treats the array as leaked, since its length differs from the requested size
<!-- YW5zOjE= -->
> Rent returns an array of length at least n (power-of-two buckets), and it is not cleared: the slots beyond the requested count can carry stale data from an earlier renter. In the deck's measurement, summing the whole 1024-byte buffer gave 7120 instead of 1000. Always slice to the count you asked for or actually filled. Nothing throws, which is what makes the bug silent.
> Ref: Aula/class-08 deck, "Worked example 8 (list L08 Q10): the ArrayPool length bug", "Pitfalls 2: pools"; rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit) and Common pitfalls; Kokosa 2e ch 14 Advanced Techniques
