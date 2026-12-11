---
quiz: "Class 06 — The Memory Hierarchy and Cache-Friendly Code: concepts"
tags:
  locality-org: "Locality and cache organisation"
  misses: "Miss classes, prefetching and the TLB"
  loops-layout: "Loop orders, tiling and C# data layout"
---

## locality-org

Q: A stride-1 scan of an `int[]` has excellent spatial locality. What makes a stride-$k$ scan worse, for strides smaller than a cache line?
- It uses only a fraction of each 64-byte line it fetches, so more lines are loaded per useful byte
- It forces every access into the same cache set, so each new line evicts the line before it
- It reuses each element k times, so the extra temporal locality pushes other data out of cache
- It disables the hardware prefetcher, since only stride-1 patterns are ever detected by it
<!-- YW5zOjA= -->
> Caches move whole 64-byte lines. Stride 1 uses every byte of each line it brings in; a stride-$k$ scan uses about $1/k$ of each line, so it transfers more lines for the same useful data. Prefetchers detect constant-stride streams too, not only stride 1.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Locality); CS:APP 3e §6.2

Q: A cache address is split into tag, set index and block offset. What does the set index decide?
- Which byte inside the 64-byte line the access reads or writes, once the line is found
- Which line within a set holds the data, chosen by the replacement policy on every access
- Which set the line must live in; only that set's E ways are searched for a matching tag
- Which cache level is searched first, so L1 is skipped when the index bits are all ones
<!-- YW5zOjI= -->
> The middle bits choose the set; the $E$ lines (ways) of that set are searched in parallel by tag. The byte within the line is the block offset, and which way holds the line is decided by the tag match — the address does not encode it.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Cache organization); CS:APP 3e §6.4

## misses

Q: A loop walks down a column of a row-major `float` matrix with 4096-byte rows, on a 32 KB 8-way L1 with 64-byte lines. It thrashes even though most of the cache is empty. Which kind of miss is this?
- Cold misses, since every element of the column is touched for the very first time
- Capacity misses, since the column's lines together exceed the size of the whole L1
- TLB misses, since each row sits on its own page and translations are never cached
- Conflict misses, since every row maps to the same set and over 8 hot lines fight there
<!-- YW5zOjM= -->
> Adding 4096 ($2^{12}$) to an address leaves bits 6–11 — the set index of this L1 — unchanged, so every row's element lands in the same set. That set holds 8 lines, so the 9th evicts the 1st before it is reused, while the rest of the cache sits idle. A capacity miss needs a working set larger than the cache, which is not the case here.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Miss classes); CS:APP 3e §6.4

Q: Which fix targets conflict misses caused by a power-of-two row length in a matrix?
- Tiling the loops so that the three active tiles fit together in the target cache level
- Padding each row with a few extra elements so consecutive rows start in different sets
- Allocating the matrix earlier, so its first touch happens before the timed region begins
- Switching from a flattened array to a jagged one so each row has its own bounds check
<!-- YW5zOjE= -->
> Padding the row length (for example $n + 8$ doubles) breaks the power-of-two aliasing, spreading rows over different sets. Tiling attacks capacity misses, and touching data earlier only moves cold misses out of the timed region.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Miss classes) and Common pitfalls; CS:APP 3e §6.4

Q: Why does hardware prefetching help a constant-stride array walk but not a linked-list traversal?
- Linked lists live in the large object heap, which the prefetcher is not allowed to read
- The prefetcher works only on arrays of primitive types and ignores references to objects
- The next node's address is known only after the current load completes, so no stride exists
- Linked-list nodes are smaller than a cache line, so the prefetcher discards them as waste
<!-- YW5zOjI= -->
> Prefetchers detect sequential and constant-stride streams and fetch ahead. In `node = node.Next` each address is the result of the previous load, so nothing can be fetched early and every hop pays the full latency — a cache-missing chain runs at one DRAM latency per element.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Hardware prefetching); CS:APP 3e §6.2

Q: An access pattern touches one element per 4 KB page across a large array. Why can it run slower than its cache misses alone would predict?
- Each access also misses the TLB, since the pages touched exceed the TLB's reach
- Each access triggers a page fault, since the OS unmaps pages that are touched once
- Each access flushes the store buffer, since crossing a page orders all pending writes
- Each access evicts the whole L1, since a new page invalidates all lines of the old one
<!-- YW5zOjA= -->
> The TLB caches address translations; its reach is entries $\times$ page size. One access per page across many pages exceeds that reach, so each access pays a page walk on top of the cache miss. Page faults happen on first touch, not on every access to a mapped page.
> Ref: rules/06_memory-hierarchy.md, Key concepts (TLB); CS:APP 3e §6.6

## loops-layout

Q: For row-major `double` matrices in matrix multiply, why is the `ikj` loop order faster than `ijk`, even though `ikj` stores to C inside its inner loop?
- The store to C is removed by the JIT, so the inner loop of ikj performs only two loads
- ikj performs fewer multiplications in total, since it reuses one element of A per inner loop
- ijk keeps its running sum in a local, which spills to the stack and joins the critical path
- ikj walks B and C row-wise at stride 1, while ijk walks B down a column, one miss per access
<!-- YW5zOjM= -->
> Both orders do the same arithmetic; the inner loop's access pattern decides the misses. In `ikj` both streams are row-wise, about $16/B$ misses per iteration; in `ijk` B is walked column-wise, so it misses on every access, $1 + 8/B$ in total. The store hits the same line that the loop just used.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Misses per iteration for matrix multiply); CS:APP 3e §6.6

Q: In a tiled matrix multiply over `double`s, how is the tile size $T$ chosen?
- So that one tile fills exactly one 64-byte line, removing every spatial-locality miss
- So that the three tiles in use fit the target cache together, about 3·T²·8 bytes at most
- So that T is a power of two, letting the JIT turn every tile index into a cheap shift
- So that T equals the number of ways in the cache, which avoids conflict misses entirely
<!-- YW5zOjE= -->
> Tiling works when the tiles being reused stay resident: roughly $3T^2 \cdot 8 \le C$ for the cache level you target. Power-of-two sizes are, if anything, a conflict-miss risk, and the measured best is often smaller than the formula because other data share the cache.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Blocking / tiling); CS:APP 3e §6.6

Q: Why is iterating a `List<Particle>`, where `Particle` is a class, slower than iterating a `Particle[]`, where `Particle` is a struct?
- The list holds references, so each element is a dependent load to wherever the object lives
- The list checks its version number on every access, which costs one DRAM read per element
- The struct array is stored on the stack, so its elements never need to come from the cache
- The list is a linked list internally, so each access walks from the head to the element
<!-- YW5zOjA= -->
> `List<T>` is backed by a contiguous array, but for a class that array holds references; every element access is a dependent load to the object, wherever it was allocated — pointer chasing. A struct array stores the data inline, contiguously. A large struct array lives on the heap, not the stack.
> Ref: rules/06_memory-hierarchy.md, Key concepts (C# data structures and locality); CS:APP 3e §6.5

Q: When is a jagged `double[][]` the right choice over a flattened `double[]` with `i * n + j` indexing?
- When the matrix is square and large, since each row can then be prefetched independently
- When the inner loop walks columns, since each column becomes a separate contiguous row
- When rows have different lengths, accepting one extra dependent load per row it accesses
- When the code is a hot numeric kernel, since jagged rows skip all their bounds checks
<!-- YW5zOjI= -->
> A jagged array is an array of references to separately allocated rows: each row is contiguous, but reaching a row is an extra dependent load and rows may be scattered. That cost is worth it when rows differ in length; for hot numeric code the flattened `T[]` is the default. Jagged storage does not transpose anything — columns are still strided.
> Ref: rules/06_memory-hierarchy.md, Key concepts (C# data structures and locality); CS:APP 3e §6.5
