---
quiz: "Class 06 — The Memory Hierarchy and Cache-Friendly Code: concepts"
tags:
  foundations: "Foundations: set mapping, stride misses and AMAT"
  misses: "Miss classes, prefetching and the TLB"
  loops-layout: "Loop order, tiling and C# data layout"
---

## foundations

Q: An $(S, E, B)$ cache ($S$ sets, $E$ ways, $B$-byte lines) uses the usual index bits. Which set does address $A$ map to, and which strides make every access compete for one set?
- $\text{set}(A) = A \bmod S$; any stride that is a multiple of $S$ bytes sends every access into the same set of $E$ ways
- $\text{set}(A) = \lfloor A/B \rfloor \bmod S$; strides that are multiples of $S B = C/E$ bytes (4096 on the i7-9750H L1d) hit one set
- $\text{set}(A) = \lfloor A/(S B) \rfloor \bmod E$; strides that are multiples of $E B$ bytes hit one way, so only $E$ lines stay usable
- $\text{set}(A) = \lfloor A/B \rfloor \bmod E$; strides that are multiples of the line size $B$ make every access fall into a single set
<!-- YW5zOjE= -->
> Dropping the $b$ offset bits gives the block number $\lfloor A/B\rfloor$; its low $s$ bits are the set. Adding $kSB$ adds $kS$ to the block number, which leaves it unchanged mod $S$. So $SB = C/E$ is the critical stride: on the i7-9750H L1d ($32\,\text{KB}$, 8-way, 64 sets) it is 4096 bytes, one page, and a walk with that stride uses one set of 8 lines — 512 bytes of effective capacity instead of 32 KB.
> Ref: Aula/class-06 deck, "Proposition 1: which set an address uses", "Corollary: the critical stride", "Definitions: cache geometry $(S, E, B, m)$"; rules/06_memory-hierarchy.md, Key concepts (Cache organization); CS:APP 3e §6.4

Q: Let $H_1$ be the L1 hit time, $m_1$ the L1 miss rate, $H_2$ the L2 hit time, $m_2$ the L2 *local* miss rate (misses in L2 over accesses that reach L2) and $P_2$ the L2 miss penalty. Which average memory access time is correct?
- $H_1 + m_1 H_2 + m_2 P_2$, since each level's misses pay the next level's cost independently of the level above it
- $m_1 H_1 + m_2 H_2 + P_2$, since only the accesses that miss pay a level's hit time and every access pays memory
- $H_1 + m_1 m_2 (H_2 + P_2)$, since an access reaches L2 and memory only when it misses in both of the cache levels
- $H_1 + m_1(H_2 + m_2 P_2)$, since the L1 miss penalty is itself the AMAT of an access served from L2 downwards
<!-- YW5zOjM= -->
> One level: every access pays $H_1$ and a fraction $m_1$ also pays the penalty $P_1$. That penalty is the time to get the line from L2, itself an AMAT: $P_1 = H_2 + m_2 P_2$. Substituting gives the nested form; $m_1 m_2$ is the *global* miss rate, and mixing local and global rates is a listed pitfall. On an out-of-order core several misses overlap, so AMAT bounds latency, not the throughput of independent loads.
> Ref: Aula/class-06 deck, "Proposition 3: average memory access time (AMAT)", "AMAT as a tree", "Worked example 5: two-level AMAT (H&P)"; rules/06_memory-hierarchy.md, Key concepts (Hierarchy); H&P 6e App. B

Q: A `long[]` ($w = 8$ bytes) much larger than the cache is scanned with stride $k$ from a line boundary, with $B = 64$-byte lines and no prefetching. How many misses per access does it take?
- $\min(1, kw/B)$: $1/8$ at stride 1, $1/2$ at stride 4, and one miss per access from stride 8 on
- $kw/B$ at every stride, so stride 16 gives two misses per access, one for each line it crosses
- $1/k$, since each line holds $k$ elements of the scan whatever the element size or line size is
- $B/(kw)$, since a line serves more of the accesses as the stride grows, until it serves only one
<!-- YW5zOjA= -->
> Consecutive accesses are $kw$ bytes apart. If $kw < B$, one line serves $B/(kw)$ accesses and only the first misses (the array is never reused), a rate of $kw/B$; if $kw \ge B$, every access is in a new line. So a stride-16 loop over `int`s does $1/16$ of the work of stride 1 but loads every line and can take a similar time. Prefetching hides latency for such streams but cannot reduce the lines moved.
> Ref: Aula/class-06 deck, "Proposition 2: misses of a stride-$k$ scan", "Definitions: locality and stride"; rules/06_memory-hierarchy.md, Key concepts (Locality); CS:APP 3e §6.2

## misses

Q: A loop walks down a column of a row-major `float` matrix with 4096-byte rows, on a 32 KB 8-way L1 with 64-byte lines. It thrashes even though most of the cache is empty. Which kind of miss is this, and what fixes it?
- Cold misses, since every element of the column is touched for the very first time; touch the data earlier
- Capacity misses, since the column's lines together exceed the whole L1; tile the loop to shrink the set
- TLB misses, since each row sits on its own page and translations are never cached; use larger pages
- Conflict misses, since every row maps to one set of 8 ways; pad each row so rows start in other sets
<!-- YW5zOjM= -->
> 4096 bytes is this L1's critical stride, so every row's element lands in the same set; its 8 ways hold 8 lines and the 9th evicts the 1st while the rest of the cache sits idle. The test: the misses would disappear in a fully associative cache of the same size, so they are conflict misses. Padding the row length by a line or so (for example $n + 8$ doubles) breaks the aliasing; tiling attacks capacity misses.
> Ref: Aula/class-06 deck, "Corollary: the critical stride", "Definitions: hit, miss, and the three Cs", "Worked example 7: power-of-two rows (problem)", "Pitfalls (1): layout and order"; rules/06_memory-hierarchy.md, Key concepts (Miss classes); CS:APP 3e §6.4

Q: Why does hardware prefetching help a constant-stride array walk but not a linked-list traversal?
- Linked lists live in the large object heap, which the prefetcher is not allowed to read
- The prefetcher works only on arrays of primitive types and ignores references to objects
- The next node's address is known only after the current load completes, so no stride exists
- Linked-list nodes are smaller than a cache line, so the prefetcher discards them as waste
<!-- YW5zOjI= -->
> Prefetchers detect sequential and constant-stride streams and turn a latency problem into a bandwidth problem. In `node = node.Next` each address is the result of the previous load, so nothing can be fetched early and the out-of-order core cannot overlap the loads: a cache-missing chain runs at one full latency per element. That is exactly why the deck's latency benchmark is a pointer chase over a Sattolo permutation.
> Ref: Aula/class-06 deck, "Hardware prefetching", "Pointer chasing: objects all over the heap", "Benchmark design: latency with a pointer chase"; rules/06_memory-hierarchy.md, Key concepts (Hardware prefetching)

Q: An access pattern touches one element per 4 KB page across a large array. Why can it run slower than its cache misses alone would predict?
- Each access also misses the TLB, since the pages touched exceed the TLB's reach
- Each access triggers a page fault, since the OS unmaps pages that are touched once
- Each access flushes the store buffer, since crossing a page orders all pending writes
- Each access evicts the whole L1, since a new page invalidates all lines of the old one
<!-- YW5zOjA= -->
> The TLB caches virtual-to-physical translations; its reach is entries × page size (64 × 4 KiB = 256 KiB in the deck's example). A sequential scan misses it once per 512 `double`s, but one access per page across many pages pays a page walk on top of any cache miss — even when the data sit in L2. Page faults happen on first touch, not on every access to a mapped page.
> Ref: Aula/class-06 deck, "The TLB and its reach", "Threats to validity for memory benchmarks"; rules/06_memory-hierarchy.md, Key concepts (TLB); CS:APP 3e §9.6

## loops-layout

Q: For row-major `double` matrices in matrix multiply, why is the `ikj` loop order faster than `ijk`, even though `ikj` stores to C inside its inner loop?
- The store to C is removed by the JIT, so the inner loop of ikj performs only two loads
- ikj performs fewer multiplications in total, since it reuses one element of A per inner loop
- ijk keeps its running sum in a local, which spills to the stack and joins the critical path
- ikj walks B and C row-wise at stride 1, while ijk walks B down a column, one miss per access
<!-- YW5zOjM= -->
> Same arithmetic; the inner loop's strides decide the misses. `ikj` streams B and C at stride 1 (with $B = 64$: 0.25 misses per iteration), `ijk` walks B with stride $8n$ bytes (1.125). The .NET 10 listings add a second reason: the `ikj` span loop has no bounds checks, while `ijk` keeps two checks and an `imul` per iteration. The store hits the line the loop just used.
> Ref: Aula/class-06 deck, "Matrix multiply: misses per inner-loop iteration (CS:APP 6.6.2)", "Real listings: the matrix-multiply inner loops"; rules/06_memory-hierarchy.md, Key concepts (Misses per iteration for matrix multiply); CS:APP 3e §6.6.2

Q: In a tiled matrix multiply over `double`s aimed at the i7-9750H's 32 KB L1d, how is the tile size $T$ chosen?
- So that one tile fills exactly one 64-byte line, removing every spatial-locality miss
- So that the three tiles in use fit the target cache together, about 3·T²·8 bytes at most
- So that T is a power of two, letting the JIT turn every tile index into a cheap shift
- So that T equals the number of ways in the cache, which avoids conflict misses entirely
<!-- YW5zOjE= -->
> $3T^2 w \le C$ gives $T \le \sqrt{C/(3w)} = \sqrt{32768/24} \approx 36.9$; round down to a multiple of 8 so tile rows are whole lines: 32 (24,576 bytes). For the 256 KB L2 the bound is about 104. These are upper bounds: associativity, code and other data shrink the usable space, so tune by measurement — and compare tiled and untiled results with a tolerance, since tiling reorders the additions.
> Ref: Aula/class-06 deck, "Proposition 4: how big a tile may be", "Tiled ikj in C#", "Worked example 8: choosing a tile size"; rules/06_memory-hierarchy.md, Key concepts (Blocking / tiling)

Q: Why is iterating a `List<Particle>`, where `Particle` is a class, slower than iterating a `Particle[]`, where `Particle` is a struct?
- The list holds references, so each element is a dependent load to wherever the object lives
- The list checks its version number on every access, which costs one DRAM read per element
- The struct array is stored on the stack, so its elements never need to come from the cache
- The list is a linked list internally, so each access walks from the head to the element
<!-- YW5zOjA= -->
> `List<T>` is backed by a contiguous array, but for a class that array holds references: every element access is a dependent load to the object, wherever it was allocated — pointer chasing. A struct array stores the data inline. The deck's pitfall: replacing the list with a struct array and then storing references inside the struct brings the pointer chasing back.
> Ref: Aula/class-06 deck, "Pointer chasing: objects all over the heap", "Pitfalls (1): layout and order"; rules/06_memory-hierarchy.md, Key concepts (C# data structures and locality); CS:APP 3e §6.5

Q: When is a jagged `double[][]` the right choice over a flattened `double[]` with `i * n + j` indexing?
- When the matrix is square and large, since each row can then be prefetched independently
- When the inner loop walks columns, since each column becomes a separate contiguous row
- When rows have different lengths, accepting one extra dependent load per row it accesses
- When the code is a hot numeric kernel, since jagged rows skip all their bounds checks
<!-- YW5zOjI= -->
> A jagged array holds references to separately allocated rows: the inner loop over one row is as tight as a span, but reaching each row is one extra dependent load and rows may be scattered. Worth it when rows differ in length; for hot numeric code the flat `T[]` is the default. `T[,]` is contiguous but checks both dimensions on each access. Jagged storage transposes nothing: columns are still strided.
> Ref: Aula/class-06 deck, "C# array shapes", "Real listings: jagged rows and a column walk", "Real listings: summing a matrix — flat span vs. T[,]"; rules/06_memory-hierarchy.md, Key concepts (C# data structures and locality)
