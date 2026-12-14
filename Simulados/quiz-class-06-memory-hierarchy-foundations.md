---
quiz: "Class 06 — The Memory Hierarchy and Cache-Friendly Code: foundations"
tags:
  foundations: "Foundations: why the hierarchy works and when a loop is memory-bound"
  formal-setup: "The cache model: (S, E, B, m) and misses per iteration"
  conditions: "When a miss is a conflict and when a loop rewrite is legal"
  assumptions: "Assumptions behind the miss counts and the mountain kernel"
  formal-results: "Stating the stride and set-mapping results"
  empirics: "Measuring it: warm vs. cold data, hardware counters"
---

## foundations

Q: A memory hierarchy puts small, fast levels (L1, L2, L3) in front of DRAM, each holding 64-byte lines copied from the level below. Why does typical code see an average access time close to the fast levels, and when does that stop holding?
- Because every load is served from L1 after its first touch, whatever the working set, so it fails only on cold misses
- Because the prefetcher fetches every line in advance, so it fails only when more threads run than the CPU has cores
- Because of locality: most accesses reuse recent lines or neighbours; it fails when the access pattern defeats reuse
- Because out-of-order execution hides DRAM latency, so it fails only when the loop body has a data-dependent branch
<!-- YW5zOjI= -->
> Caches pay off only because programs show temporal locality (reusing recent data) and spatial locality (using the rest of a fetched line). When the working set outgrows a level, or the stride wastes most of each line, or pointer chasing makes each address unpredictable, the hit rate falls and the average approaches DRAM's latency. L1 is far too small to keep everything after first touch, prefetchers only follow regular streams, and an out-of-order window cannot cover hundreds of cycles if every load misses.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Locality; Hierarchy); Aula/class-06 deck, "Definitions: locality and stride", "The hierarchy (numbers: CS:APP Fig. 6.39, Haswell)", "Hardware prefetching"; CS:APP 3e §6.2-6.3

Q: The course says a loop is either compute-bound (the latency and throughput bounds of Classes 04-05) or memory-bound. A loop streams over a `double[]` far larger than L3. What does that mean for a change that halves its arithmetic instructions?
- It halves the run time, because the iron law makes time proportional to the dynamic instruction count in every regime
- It changes little if the loop is memory-bound, since lines fetched from DRAM set the time; fix the access pattern first
- It doubles throughput only if the loop is also stride 1, because the prefetcher issues one fetch per arithmetic instruction
- It makes the loop compute-bound, since with fewer instructions the out-of-order window hides every DRAM access
<!-- YW5zOjE= -->
> In a memory-bound loop the core spends most of its time waiting for lines, so the arithmetic is not on the critical resource; removing half of it leaves the bound unchanged (the iron law's CPI rises to absorb it). The course rule is to know which bound you hit before optimising. The prefetcher works on address streams, not per arithmetic instruction, and fewer instructions do not make DRAM latency shorter.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Hierarchy); Aula/class-06 deck, "Motivation: the core is fast, memory is far"; CS:APP 3e §6.6

## formal-setup

Q: A cache is described by $(S, E, B, m)$: $S = 2^s$ sets, $E$ lines per set, $B = 2^b$ bytes per block and $m$-bit addresses. Which description of its capacity and of the address split is correct?
- $C = S \cdot E \cdot B$; the low $b$ bits are the offset, the next $s$ bits the set index, the top $t = m-s-b$ bits the tag
- $C = S \cdot B$; the low $s$ bits are the set index, the next $b$ bits the block offset, the top $t = m-s-b$ bits the tag
- $C = S \cdot E \cdot B$; the top $s$ bits are the set index, the low $b$ bits the block offset, the middle $t = m-s-b$ the tag
- $C = E \cdot B$; the low $b$ bits are the block offset, the next $t$ bits the tag, and the top $s = m-t-b$ bits the set index
<!-- YW5zOjA= -->
> Each of the $S$ sets holds $E$ lines of $B$ bytes, so $C = S\cdot E\cdot B$. The offset must be the low bits (it picks a byte inside the line); the set index is taken from the middle bits so that consecutive lines go to consecutive sets. With the set in the top bits, a contiguous array would pile into one set and conflict constantly; the tag is whatever is left above the index.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Cache organization); Aula/class-06 deck, "Definitions: cache geometry $(S, E, B, m)$", "Set-associative lookup"; CS:APP 3e §6.4

Q: Multiply row-major $n \times n$ `double` matrices with $B$-byte lines and large $n$; a stride-1 stream misses $8/B$ times per access and a column-wise stream once. Inner loops: `ijk` reads A by row, B by column; `ikj` reads B and C by row; `jki` reads A and C by column. Which count of misses per inner iteration is right?
- `ijk` $16/B$, `ikj` $1 + 8/B$, `jki` $2$; `ijk` is the best order since its streams are read and never written
- `ijk` $1 + 8/B$, `ikj` $2$, `jki` $16/B$; `jki` is the best order since column walks reuse the same line in each row
- `ijk` $2$, `ikj` $16/B$, `jki` $1 + 8/B$; `ikj` is the best order since its inner loop holds one operand in a register
- `ijk` $1 + 8/B$, `ikj` $16/B$, `jki` $2$; `ikj` is the best order since both of its inner-loop streams are stride 1
<!-- YW5zOjM= -->
> Add one term per stream: `ijk` has one row stream ($8/B$) and one column stream (1); `ikj` has two row streams ($2 \cdot 8/B = 16/B$); `jki` has two column streams (2). With $B = 64$ that is 1.125, 0.25 and 2.0. The model assumes large $n$, so a column walk never finds its line still cached; the count of loads and stores is the same for all orders, only the misses differ.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Misses per iteration for matrix multiply); Aula/class-06 deck, "Matrix multiply: misses per inner-loop iteration (CS:APP 6.6.2)", "Two of the six orders in C#"; CS:APP 3e §6.6.2

## conditions

Q: In an $E$-way set-associative cache of capacity $C$, a miss is classified as compulsory, capacity or conflict. Which condition makes a given miss a conflict miss?
- The line is touched for the first time, so no level of the hierarchy has held it since the program began running
- The loop's working set is larger than $C$, so some live line must be evicted whatever set it happens to map to
- Another core wrote to the line, so this core's copy was invalidated before the reuse that would have hit it
- More than $E$ live lines map to its set although the working set fits in $C$; a fully associative cache would hit
<!-- YW5zOjM= -->
> A line can live only in its own set, so once $E+1$ hot lines share a set they evict each other even with most of the cache empty; the test is that a fully associative cache of the same size would have hit. First touch is compulsory; a working set above $C$ is capacity (fixed by tiling, not padding); invalidation by another core is a coherence effect, not one of the three Cs.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Miss classes); Aula/class-06 deck, "Definitions: hit, miss, and the three Cs", "Set-associative lookup"; CS:APP 3e §6.4

Q: `Ijk` sets `c[i*n+j] = sum` after an inner loop over $k$; `Ikj` runs `c[i*n+j] += a[i*n+k] * b[k*n+j]` with $j$ innermost; `a`, `b`, `c` are distinct `double[]` of $n^2$ elements. Under which condition do both leave the same C?
- When `c` is zeroed before `Ikj` runs: `Ikj` adds into C while `Ijk` overwrites it; per element, $k$ still ascends
- Only when all values are integers, since swapping the loops changes the order in which the `double` products are added
- Only when $n$ is a multiple of 8 (one line of doubles), since otherwise `Ikj` skips the last partial line of each row
- Always, with no condition, since loop interchange only reorders iterations and can never change what the loop nest computes
<!-- YW5zOjA= -->
> `Ikj` reads the old value of each `c` element and adds to it, so it is only equal to `Ijk` if C starts at zero (the rules mark it "c must start zeroed"). For a fixed $(i, j)$ the products are still added in ascending $k$, so the floating-point result is bit-identical once that holds. Interchange is not unconditionally safe: it changed an overwrite into an accumulation, and the line size has no effect on which elements are computed.
> Ref: rules/06_memory-hierarchy.md, Code patterns (flattened row-major matrix); Aula/class-06 deck, "Matrix multiply: misses per inner-loop iteration (CS:APP 6.6.2)", "Two of the six orders in C#"; CS:APP 3e §6.6.2

## assumptions

Q: The matrix-multiply count of misses per inner iteration assumes $n$ is large. What does that assumption buy, and what changes if $n$ is small?
- It makes the count exact only when $n$ is a power of two; for other $n$ the column streams hit thanks to implicit padding
- It makes every loop order compute-bound, so the counted misses do not matter for small and large matrices alike
- A column walk's lines are evicted before reuse, so each access misses; for small $n$ the matrices stay cached and hit
- It keeps the hardware prefetcher off, since the prefetcher engages only when the matrices are smaller than the L1
<!-- YW5zOjI= -->
> "One miss per access" for a column stream holds only if the $n$ lines a column touches cannot all stay in cache until the next column reuses them; that is what large $n$ guarantees. For small matrices the whole working set fits, the column lines are reused, and the loop orders converge. Power-of-two sizes add conflict misses rather than remove them, and prefetching is strongest on large regular streams, not switched off by them.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Misses per iteration for matrix multiply); Aula/class-06 deck, "Matrix multiply: misses per inner-loop iteration (CS:APP 6.6.2)", "Exercise 1: answer"; CS:APP 3e §6.6.2

Q: The memory-mountain kernel reads a `long[]` with several independent accumulators (`a0`..`a3`) instead of one. What assumption does this protect, and what breaks with a single accumulator?
- It assumes the JIT unrolls nothing; with one accumulator the JIT would vectorise the loop and overstate the throughput
- It keeps the loop memory-bound; with one accumulator the add chain's latency can cap the L1 ridge, measuring the core
- It assumes the GC never moves `data`; with one accumulator the array could be relocated mid-run and corrupt the stride
- It keeps each accumulator on its own cache line; with one accumulator all writes hit one line and cause false sharing
<!-- YW5zOjE= -->
> The mountain is meant to show read throughput of the memory system, so the core must never be the limit. One accumulator makes each add wait for the previous one: one dependent add per element, which in L1 is slower than the cache can deliver data, so the top ridge measures the add latency (Class 04), not L1. Accumulators live in registers, not cache lines, and the GC does not change the stride pattern.
> Ref: rules/06_memory-hierarchy.md, Key concepts (The memory mountain), Code patterns (memory-mountain kernel); Aula/class-06 deck, "The memory mountain (CS:APP 6.6.1) in C#"; CS:APP 3e §6.6.1

## formal-results

Q: Scan a cold array of 8-byte elements, much larger than the cache, with stride $k$ elements and lines of $B$ bytes ($B$ a multiple of 8). Which statement of the lines fetched per access is correct and complete?
- $8/(kB)$ for every $k$, since a larger stride skips more elements and therefore touches fewer lines per access
- $\min(1, 8k/B)$: linear in $k$ while $k < B/8$, then one line per access, since each access lands in a new line
- $8k/B$ for every $k$, without bound, since at large strides each access fetches its line and its TLB entry as well
- $1$ for every $k > 1$, since any stride above one removes spatial locality, and each access fetches a fresh line
<!-- YW5zOjE= -->
> One line holds $B/8$ elements, so a stride-$k$ scan uses $B/(8k)$ of them per line and fetches $8k/B$ lines per access, until $k \ge B/8$, where every access is in a different line and the count saturates at 1. The hypotheses matter: the array must not already be cached (cold, larger than the cache) or the lines are reused. TLB misses are a separate cost, not extra lines, and stride 2 still uses half of each line.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Locality); Aula/class-06 deck, "Proposition 2: misses of a stride-$k$ scan"; CS:APP 3e §6.2

Q: For a cache with $2^s$ sets, $E$ ways and $2^b$-byte lines (the set index is address bits $b$ to $b+s-1$), which statement about when two addresses map to the same set is correct?
- Two addresses share a set if and only if they lie less than $B$ bytes apart, i.e. in the same line or an adjacent one
- Two addresses share a set if and only if their tags are equal, so addresses $2^{b+s}$ apart never collide in a set
- Addresses that differ by a multiple of $C = S \cdot E \cdot B$ share a set, and no other pair of addresses ever does
- Two addresses share a set iff bits $b$ to $b+s-1$ agree, so any two a multiple of $2^{b+s}$ apart always collide
<!-- YW5zOjM= -->
> The set is chosen by the index bits alone, so adding any multiple of $2^{b+s}$ leaves them unchanged: with $b = s = 6$, elements 4096 bytes apart (a column of a 1024-`float` row-major matrix) all land in one set, and more than $E$ of them thrash. Multiples of $C$ are a special case of this, not the only one; addresses one line apart go to adjacent sets; equal tags with different index bits go to different sets.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Cache organization; Miss classes); Aula/class-06 deck, "Proposition 1: which set an address uses", "Corollary: the critical stride"; CS:APP 3e §6.4

## empirics

Q: You benchmark a scan of a 4 MB array with BenchmarkDotNet; the array is filled in `[GlobalSetup]` and every iteration scans it again. Which threat does the course flag here, and how do you deal with it?
- The JIT drops the scan because the array never changes; mark the array field `readonly` so that the whole loop is kept
- The GC moves the array between iterations; pin it with `fixed` inside the benchmark method so its address is stable
- Setup and prior iterations leave the data cached, so it is timed warm; say which case you measured, or size it past LLC
- The first iteration always misses to DRAM and inflates the mean; drop that iteration by hand from the summary table
<!-- YW5zOjI= -->
> Filling the array touches every line, and each iteration reuses the same data, so a working set that fits in the LLC is timed warm. That is fine if the real workload is warm too; the error is generalising to a cold, larger production workload (or the reverse) without saying which case was measured. BenchmarkDotNet already separates warm-up from measurement, and neither `readonly` nor pinning addresses cache residency.
> Ref: rules/06_memory-hierarchy.md, Common pitfalls; Aula/class-06 deck, "Benchmark design: what to control", "Threats to validity for memory benchmarks"

Q: You claim `ikj` beats `ijk` because it causes fewer cache misses, not for some other reason. Which measurement supports that causal claim?
- Add `[HardwareCounters(HardwareCounter.CacheMisses)]` (Windows, elevated) or `perf stat`; check misses fall with time
- Add `[MemoryDiagnoser]` and check that `ikj` allocates fewer bytes, since a cache miss is reported as an allocation
- Compare the disassembly and count the inner-loop loads, since each load in the inner loop is one cache miss (cold)
- Run both at $n = 16$ so that the timing noise is small, since tiny sizes show the cache-miss difference most clearly
<!-- YW5zOjA= -->
> A time ratio shows that `ikj` is faster; a cache-miss counter read alongside it shows that misses moved with the time, which ties the speed-up to the mechanism. `[MemoryDiagnoser]` counts managed allocations, not misses; a load is a miss only if its line is absent; and at $n = 16$ all three matrices fit in L1, so there are almost no misses to compare.
> Ref: rules/06_memory-hierarchy.md, Key concepts (Measuring); Aula/class-06 deck, "PMU counters for the memory system", "Lab brief"
