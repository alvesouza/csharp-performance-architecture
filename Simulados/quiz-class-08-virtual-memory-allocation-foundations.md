---
quiz: "Class 08 — Virtual Memory, Allocators and Allocation-free C#: foundations"
tags:
  foundations: "Foundations: the costs of one allocation and of translation"
  formal-setup: "The models: 4-level paging and allocator utilization"
  conditions: "When a pooled buffer is safe and when pooling pays"
  assumptions: "Assumptions behind 0 B and TLB reach, and what each buys"
  formal-results: "Stating translation and the reserve/commit/resident order"
  empirics: "Measuring it: allocated bytes, tests and predictions"
---

## foundations

Q: The course splits the cost of one managed `new` in .NET into three parts. Which split, with what drives each part, is correct?
- Allocate (a pointer bump), touch (fresh lines and pages: misses, faults), reclaim (the next GC and copying survivors)
- Allocate (a free-list search), touch (zeroing by the constructor), reclaim (an explicit free at the end of the scope)
- Allocate (one kernel call per object), touch (nothing, as new memory is cached), reclaim (reference counts on copies)
- Allocate (a global heap lock), touch (copying the MethodTable into the object), reclaim (a finalizer for every object)
<!-- YW5zOjA= -->
> In .NET allocation is a per-thread pointer bump, so the call site is cheap. The memory handed out is not in cache, and new pages may need a fault, zero-fill and TLB miss on first touch; and every byte brings the next GC closer, where survivors are copied. There is no free-list search or explicit free, no kernel call per object, objects only point to their MethodTable, and only types with a finalizer are finalized.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Bump allocation in .NET); Aula/class-08 deck, "Motivation 1: the three costs of one new", "The full cost of a managed allocation"; Kokosa 2e ch 6

Q: On x86-64 with 4-level paging, a load's virtual address must be translated before the data can be read. What does a TLB miss cost under this model, and what normally hides that cost?
- One extra read of a single flat page table indexed by the whole page number, hidden by the L1 data cache
- Up to 4 dependent reads, one per level, before the data read; the TLB caches translations to skip it
- A trap into the kernel on each miss to rebuild the mapping from disk; large pages hide it by avoiding the kernel
- Nothing measurable, since the page offset is copied unchanged and the data read can start before the translation
<!-- YW5zOjE= -->
> The walk reads one entry per level, each address depending on the previous entry: translation is a pointer chase of up to four reads (some may hit in cache). The TLB caches recent page-number translations so most loads skip the walk. A TLB miss is not a page fault: the kernel is involved only if the page is not mapped. The data read needs the physical page number, so the walk sits on the load's critical path.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); Aula/class-08 deck, "Address translation on x86-64 (4-level paging)", "The page walk as a chain of dependent loads", "The TLB in the load path"; CS:APP 3e §9.6

## formal-setup

Q: A 48-bit x86-64 virtual address is translated with 4 KiB pages and 4-level paging. Which description of how the address is split, and of the size of each table, is correct?
- A 36-bit offset and a 12-bit page number, so a single table of $2^{12}$ entries maps the whole 48-bit space
- Four 12-bit indexes, one per level, and no offset, since the last table entry points at the exact byte wanted
- Four 9-bit indexes and a 12-bit offset, each table holding $2^{12}$ one-byte entries, so one table is one page
- Four 9-bit indexes (the 36-bit VPN) and a 12-bit offset; each table is $2^{9}$ 8-byte entries, so one 4 KiB page
<!-- YW5zOjM= -->
> A 4 KiB page needs a 12-bit offset; the remaining 36 bits are the virtual page number, cut into four 9-bit indexes because a table of $2^9$ entries of 8 bytes fills exactly one 4 KiB page. The offset is never translated. One flat table for 36 bits of page number would be enormous for every process, which is why the table is multi-level.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); Aula/class-08 deck, "Address translation on x86-64 (4-level paging)", "Proposition 2: bits per level of a multi-level table"; CS:APP 3e §9.6.3

Q: In CS:APP's allocator model, $P_i$ is the total payload of allocated blocks after request $i$ and $H_k$ the heap size after $k$ requests. Which is peak utilization, and what does it trade against?
- $U_k = P_k / H_k$, the current payload over heap size; it is maximised by never coalescing free blocks at all
- $U_k = H_k / \max_{i \le k} P_i$, heap over peak payload; it is maximised by a bump pointer that never reuses
- $U_k = \max_{i \le k} P_i / H_k$, peak payload over heap; it trades against throughput, as good fits cost search
- $U_k = \max_{i \le k} P_i / k$, peak payload per request; it trades against latency, as big requests take longer
<!-- YW5zOjI= -->
> Utilization compares the most payload ever live with the heap the allocator needed to hold it; fragmentation lowers it. Throughput (requests per second) pulls the other way: best fit and coalescing save space but cost search and bookkeeping time. Never coalescing increases external fragmentation, and a bump pointer that never reuses gives high throughput and poor utilization.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocator design); Aula/class-08 deck, "Definition 5: an allocator and its two goals (CS:APP §9.9.3)", "Fragmentation, precisely"; CS:APP 3e §9.9.3

## conditions

Q: A method rents `byte[] buf = ArrayPool<byte>.Shared.Rent(n)` and later returns it. Under which condition is it safe to read and write `buf`, or a span over it?
- For as long as any reference to `buf` exists, since the pool checks for live references before handing it out again
- Until the next GC, since the pool clears and reissues all of its arrays whenever a gen0 collection runs in the process
- Until it is returned once; after `Return` no span over it may be used, and returning it twice breaks other renters
- Forever, since `Return` copies the array into the pool and leaves the caller's own array untouched and safe to use
<!-- YW5zOjI= -->
> Ownership passes back to the pool at `Return`: the same array may be rented by another caller immediately, so any later use (through the array or a span kept over it) silently corrupts their data, and a double return can hand one array to two renters. Nothing throws; the pool tracks no references and copies nothing. Forgetting to return is the harmless failure: the GC collects the array and you lose only the reuse.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Allocation-free toolkit), Common pitfalls; Aula/class-08 deck, "ArrayPool<T>: rent, slice, return", "Pitfalls 2: pools"

Q: Under which condition does pooling a buffer or an object pay off against simply allocating a fresh one in gen0 each time it is needed?
- Always, since a pooled object avoids the GC entirely and the pool's rent and return operations cost nothing
- When it is large or costly to build and is reused often; for tiny, short-lived ones a gen0 bump is often cheaper
- Only below 85,000 bytes, since larger objects live on the LOH and cannot be returned to any pool after allocation
- Only in single-threaded code, since every pool takes one global lock that serialises all rent and return calls
<!-- YW5zOjE= -->
> Gen0 allocation is a pointer bump and a short-lived object dies cheaply, so a pool's bookkeeping and synchronization can cost more than it saves for small objects. Pooling pays for large buffers (which would also push the LOH or trigger GCs) or expensive objects such as `StringBuilder`, reused often; measure before pooling. `ArrayPool<T>.Shared` uses per-core and per-thread buckets, not one global lock, and LOH arrays pool fine.
> Ref: rules/08_virtual-memory-allocation.md, Common pitfalls; Aula/class-08 deck, "Pitfalls 2: pools"; Kokosa 2e ch 6

## assumptions

Q: A team assumes that once `[MemoryDiagnoser]` reports Allocated = 0 B for a hot path, that path has no memory cost. What does the assumption ignore?
- Stack and pooled buffers still touch cache lines and pages, so traffic and misses remain; 0 B means no GC heap bytes
- Nothing, since Allocated counts every byte the code reads or writes, so 0 B proves the path never touches memory
- Only the JIT's own allocations, which are counted elsewhere and add a constant cost to every call of the method
- Only allocations on other threads, since the diagnoser counts one thread; 0 B is exact for single-threaded code
<!-- YW5zOjA= -->
> Allocated counts managed heap bytes per operation, which is what drives GC work. A `stackalloc` or rented buffer still has to be brought into cache and written, its pages may need translating or faulting in, and a 0 B version can even be slower (larger buffers, worse locality). The diagnoser does not count reads and writes, and it is not limited to JIT or to other threads' allocations.
> Ref: rules/08_virtual-memory-allocation.md, Common pitfalls; Aula/class-08 deck, "Pitfalls 3: reading memory and results"

Q: TLB-reach reasoning (reach = entries $\times$ page size) is usually done for 4 KiB pages. What changes when the same data is mapped with 2 MiB large pages instead?
- Nothing, since the TLB keeps one entry per cache line and so the page size never changes the entries needed
- Reach falls 512-fold, since one large page needs 512 entries, one for each of the 4 KiB pages it covers
- Page walks vanish, since large pages are always resident and their translation needs no page table at all
- Reach per entry grows 512-fold, as 2 MiB is 512 × 4 KiB, so a random working set that missed the TLB may now fit
<!-- YW5zOjM= -->
> Each TLB entry maps one page, so the bytes it covers scale with the page size: a 2 MiB page covers what 512 small-page entries would. A random-access working set larger than the small-page reach can fit within large-page reach, removing most walks. Large pages still need a (shorter) walk on a miss, and the core may have fewer large-page entries; look up your core's TLB sizes instead of assuming.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); Aula/class-08 deck, "Definition 3: the TLB and its reach", "The TLB in the load path", "Worked example 3 (list L08 Q8): TLB reach with large pages"; CS:APP 3e §9.6.2

## formal-results

Q: A process reserves an address range, commits part of it, and writes to some of the committed pages. Which statement about the three sets of pages in that range is correct?
- They are equal once commit returns, since the OS maps and zero-fills every committed page as soon as it is committed
- Resident $\subseteq$ committed $\subseteq$ reserved; a committed page becomes resident on first touch, by fault and zero-fill
- Committed $\subseteq$ resident $\subseteq$ reserved, since reserving already maps pages and touching one is what commits it
- Resident equals reserved, since the GC touches its whole reservation at startup so no page faults happen later on
<!-- YW5zOjE= -->
> Reserve claims addresses only; commit promises backing store for part of them; a page becomes physically resident only when first touched, which faults, has the OS zero-fill a frame and maps it (and it may later be paged out). This is why the GC's large reservation says nothing about memory use: watch working set and GC heap size, not virtual size.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Reserve, commit, touch); Aula/class-08 deck, "Definition 4: reserve, commit, resident", "Page faults and demand paging"; Kokosa 2e ch 5

Q: A memory reference hits the TLB with probability $h$, page-faults with probability $f$, and otherwise walks a resident page table. The lookup times are $t_{\text{TLB}}$, $t_{\text{walk}}$ and $t_{\text{fault}}$; every reference pays the TLB lookup first, and a fault also performs the walk that finds the invalid entry. Which is the expected translation time $\bar t$, and which term dominates when faults go to disk?
- $\bar t = t_{\text{TLB}} + (1-h)\,t_{\text{walk}} + f\,t_{\text{fault}}$; the $f$ term, as one disk fault costs about $10^6$ lookups
- $\bar t = h\,t_{\text{TLB}} + (1-h)\,t_{\text{walk}} + f\,t_{\text{fault}}$; the walk term, as a TLB miss costs about 100 hits
- $\bar t = t_{\text{TLB}} + (1-h-f)\,t_{\text{walk}} + f\,t_{\text{fault}}$; the TLB term, as nearly every reference pays it
- $\bar t = t_{\text{TLB}} + (1-h)\,(t_{\text{walk}} + t_{\text{fault}})$; the walk term, since faults are rarer than misses
<!-- YW5zOjA= -->
> Law of total expectation over the disjoint cases hit, miss with a resident table, and fault: all pay $t_{\text{TLB}}$, every non-hit (probability $1-h$, faults included) pays the walk, and only faults pay $t_{\text{fault}}$. In MOS Problem 3.16 (1 ns TLB, 100 ns walk, 6 ms fault, $h = 0.99$, $f = 10^{-4}$) the result is about 602 ns, of which 600 ns comes from faults. Dropping the walk for faults, charging the lookup only on hits, or charging a fault on every miss each break one of the stated assumptions.
> Ref: Aula/class-08 deck, "Proposition 3: effective translation time", "Worked example 4 (MOS 4e Problem 3.16; list L08 Q5)"; rules/08_virtual-memory-allocation.md, Key concepts (Pages and translation); MOS 4e ch 3

## empirics

Q: You want a unit test that fails if a span-based parse method starts allocating on the managed heap. Which measurement fits that test?
- Compare the process working set before and after one call, since each managed allocation raises it right away
- Count gen0 collections around a single call, since each allocation triggers one gen0 collection immediately
- Read `GC.GetAllocatedBytesForCurrentThread` around a warmed-up call and assert that the difference is zero
- Compare the process's virtual size before and after, since the GC reserves new address space per allocation
<!-- YW5zOjI= -->
> The per-thread allocated-bytes counter gives in a test what `[MemoryDiagnoser]` reports in a benchmark. Warming the call first keeps one-time costs (JIT, static initialisation) out of the difference. The working set moves in pages and for many reasons, gen0 GCs happen only when an allocation budget is used up, and the GC's reservation is made up front, not per object.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Measuring); Aula/class-08 deck, "Empirical side 1: measuring bytes with BenchmarkDotNet", "Empirical side 5: threats to validity"

Q: In the log-line parser lab, the baseline uses `string.Split` and `int.Parse(string)`. How does the course want the baseline's allocation result checked?
- Report Allocated only for the improved version, since the baseline is known to allocate and needs no number
- Run the baseline once on a large file and read the process's peak virtual size as its allocation per line
- Measure only time, since in .NET time follows allocated bytes exactly, so a time ratio gives the bytes ratio
- Predict bytes per line first, a `string[]` plus a string per field, then compare with Allocated per line
<!-- YW5zOjM= -->
> Writing the prediction first (string header plus 2 bytes per char, plus the array) tests your model of what an object costs; `[MemoryDiagnoser]` then checks it, and the result is reported as a ratio against the baseline in the same run. Time often follows bytes, but the course asks you to confirm it, not assume it; virtual size measures reservations, not allocations.
> Ref: rules/08_virtual-memory-allocation.md, Key concepts (Measuring); Aula/class-08 deck, "Worked example 7 (list L08 Q11): predict the parser's bytes", "Lab brief"
