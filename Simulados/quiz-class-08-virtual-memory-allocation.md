---
quiz: "Class 08 — Virtual Memory, Allocators and Allocation-free C#: concepts"
tags:
  translation: "Pages, TLB and address translation"
  allocators: "Allocators and the .NET allocation context"
  alloc-free: "Allocation-free toolkit"
---

## translation

Q: What does the TLB cache?
- Recently used cache lines of data, indexed by virtual address instead of physical address
- Recent translations from virtual page numbers to physical page numbers
- The page-table pages of all four levels, so that a page walk never reads memory
- The list of free physical frames the OS hands out when a page fault occurs
<!-- YW5zOjE= -->
> The TLB is a cache of recent VPN→PPN translations; a hit skips the page walk, a miss pays a walk of up to four dependent memory reads. It is tempting to think it caches the page tables themselves, but those live in ordinary memory (and may hit in L1/L2/L3); the TLB holds only finished translations.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); CS:APP 3e 9.3-9.6

Q: A loop makes random accesses over a large array whose cache lines mostly hit in L2, yet it still pays many translation misses. Which explanation and remedy fit?
- The array exceeds the L1 cache; shrinking each element so more lines fit in L1 removes the misses
- Each access causes a major page fault; prefetching the file from disk ahead of the loop removes them
- The page table has too many levels; switching CR3 to a flatter table at startup removes the misses
- The array spans more pages than the TLB can map; 2 MiB pages raise the reach of each TLB entry
<!-- YW5zOjM= -->
> TLB reach is entries × page size; a data set larger than the reach pays translation misses even when the data itself is cached. Large pages multiply the reach per entry by 512 (2 MiB / 4 KiB). Shrinking elements helps data-cache misses, not translation misses, and the four-level table is fixed by the architecture.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); CS:APP 3e 9.3-9.6

Q: A .NET service shows a very large virtual size in a process monitor. What should you conclude?
- Little by itself: the GC reserves a big address range up front, so watch working set and GC heap size
- It is leaking: virtual size counts committed pages, so the heap holds memory it no longer uses
- It is paging heavily: virtual size counts pages swapped out, so the working set must be tiny
- It is fragmented: virtual size counts free gaps between objects, so a compacting GC will shrink it
<!-- YW5zOjA= -->
> Reserving only claims addresses; commit charges backing store and first touch makes pages resident. The GC reserves a large range on purpose, so virtual size is meaningless as a footprint metric. The leak reading confuses reserved with committed memory, which is a different number (private bytes / commit).
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Reserve, commit, touch) and Common pitfalls; Kokosa 2e ch 2 Low-Level Memory Management

## allocators

Q: In a malloc-style allocator, what is external fragmentation?
- Header and padding bytes inside an allocated block that the payload itself does not use
- The allocator reserves more address space than it commits, so virtual size exceeds use
- Enough free memory exists in total, but no single free block is large enough for the request
- Live blocks are spread over many pages, so each access needs a separate TLB translation
<!-- YW5zOjI= -->
> External fragmentation is free memory split into pieces too small for the request, even though the sum would suffice. Padding and headers inside a block are internal fragmentation, the most common mix-up; coalescing (made O(1) by boundary tags) and segregated size classes are the usual remedies for the external kind.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocator design); CS:APP 3e 9.9

Q: What does the .NET allocation fast path do when a thread allocates a small object?
- Advances the thread's alloc_ptr by the object size and checks the result against alloc_limit
- Searches a segregated free list for the smallest block that fits, then splits off the rest
- Takes a global heap lock, bumps one shared pointer, then zeroes the object's fields in place
- Asks the OS to commit a fresh page per object, so every object starts on zeroed memory
<!-- YW5zOjA= -->
> Each thread owns an allocation context inside gen0; allocation is a pointer bump plus a limit check, with no search and no lock, over memory that was pre-zeroed. Only when alloc_ptr passes alloc_limit does the slow path fetch a new allocation quantum or trigger a GC. The free-list search is the classic malloc design the bump allocator replaces.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Bump allocation in .NET); Kokosa 2e ch 6 Memory Allocation

Q: A hot loop allocates many short-lived objects, yet a profiler shows little time at the new sites. Where does the cost of these allocations mostly appear?
- In the free-list search done on each new, which the profiler folds into the caller's frame
- In GC time and cache misses later, as memory is zeroed, collected and survivors promoted
- In boundary-tag coalescing done when each object goes out of scope at the loop's end
- In page-table walks, since each new object needs its own freshly mapped virtual page
<!-- YW5zOjE= -->
> Allocation is cheap at the call site because it is a bump; the bill (zeroing, collection, promotion, and fresh cache lines filled with short-lived garbage) arrives later and shows up as GC time. .NET does not search a free list on the fast path, and managed objects are not freed one by one at scope exit.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Bump allocation in .NET); Kokosa 2e ch 6 Memory Allocation

## alloc-free

Q: Why can a Span<T> not be stored in a class field or kept alive across an await?
- It wraps an unmanaged pointer the GC cannot track, so storing it would leak memory
- It is a reference type with a finalizer, so storing it would delay its collection
- It holds a lock on the underlying array, so keeping it would block other threads
- It is a ref struct that may point into the stack, so the compiler keeps it on the stack
<!-- YW5zOjM= -->
> Span<T> is a (reference, length) pair declared as a ref struct: it may point into a stack frame, so it must not outlive that frame on the heap. That rules out class fields, boxing, lambda capture and crossing an await. It is not an untracked pointer: the GC does track the reference inside it.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit); Kokosa 2e ch 14 Advanced Techniques

Q: A method needs a temporary char buffer whose size depends on the input. Which shape does the class recommend?
- Stackalloc exactly the input length on every call, since stack memory is free and needs no cleanup
- Stackalloc a fresh buffer inside the loop body, so each iteration gets its own scratch space
- Stackalloc up to a small constant bound, else rent from ArrayPool and return it in finally
- Always rent from ArrayPool and keep the array in a static field, so later calls skip renting
<!-- YW5zOjI= -->
> The canonical BCL shape uses stackalloc only below a small constant bound and falls back to the pool above it, returning the rented array in a finally block. Sizing stackalloc by input, or placing it in a loop, can overflow the stack, and a StackOverflowException cannot be caught.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit), Common pitfalls and Code patterns; Kokosa 2e ch 14 Advanced Techniques

Q: ArrayPool<byte>.Shared.Rent(1000) returned an array of length 1024, and the code then processes buffer.Length bytes. What goes wrong?
- The pool throws once the code writes past index 999, because the extra slots are read-only
- The extra slots may hold a previous renter's data, which is processed as if it were input
- The pool zeroes the array on return, so the last 24 slots are lost for the next renter
- The runtime treats the array as leaked, since its length differs from the requested size
<!-- YW5zOjE= -->
> Rent returns an array of length at least n, and it is not cleared: the slots beyond the requested count can carry stale data from an earlier renter. Always slice to the count you asked for or actually filled. Nothing throws, which is what makes the bug silent.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit) and Common pitfalls; Kokosa 2e ch 14 Advanced Techniques

Q: An async method reads a stream into a pooled buffer in a loop that awaits each read. Which type should hold the buffer across the awaits?
- A Memory<byte> from a MemoryPool owner, taking .Span only for the synchronous work between awaits
- A Span<byte> over a stackalloc buffer, since stack memory survives the method's suspension intact
- A ReadOnlySpan<byte> over a rented array, since read-only spans may be captured by the state machine
- A custom ref struct around a pointer, since the compiler lets ref struct locals live across awaits
<!-- YW5zOjA= -->
> Memory<T> is the heap-storable counterpart of Span<T>, so it can survive an await; you take .Span for the synchronous work in between. Every span type is a ref struct, read-only or not, and C# 13 allows ref struct locals in async methods only where they do not cross an await.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit) and Code patterns; Kokosa 2e ch 14 Advanced Techniques
