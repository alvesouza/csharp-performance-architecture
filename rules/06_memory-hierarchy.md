# Unit 06 - The memory hierarchy and cache-friendly code

> **Class** - 06 (deck: Aula/class-06/class-06-memory-hierarchy.pdf; lab: Labs/lab-06-memory-hierarchy/)
> **Main book** - CS:APP 3e §6.1-6.6 (Storage Technologies; Locality; The Memory Hierarchy; Cache Memories; Writing Cache-Friendly Code; The Impact of Caches on Program Performance)
> **Other refs** - H&P 6e ch 2 (Memory Hierarchy Design), App. B (Review of Memory Hierarchy); Stallings 8e ch 4 (Cache Memory), ch 5 (Internal Memory); Fog OC §10 (Optimizing memory access), OA §11 (Optimizing memory access); Drepper, *What Every Programmer Should Know About Memory* (2007, on disk) §2 (Commodity Hardware Today), §3 (CPU Caches), §6 (What Programmers Can Do); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 3 (§3.6 Memory Hierarchy), Ch. 8 (Optimizing Memory Accesses); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 8 (Memory-Bound Benchmarks, sections CPU Cache, Memory Layout)
> **Model course** - CMU 15-213 L9 (The Memory Hierarchy), L10 (Cache Memories) + cachelab; Cornell CS 3410 wk 9-10 (Caches 1-3; Cache Simulator); MIT 6.172 L14 (Caching and Cache-Efficient Algorithms), L15 (Cache-Oblivious Algorithms)

---
## Learning goals

- Describe the hierarchy (registers, L1, L2, L3, DRAM, storage) and why locality makes it work.
- Decompose an address into tag, set index and block offset for a given cache geometry, and classify misses (cold, capacity, conflict).
- Predict misses per inner-loop iteration from the access pattern (stride, row vs. column order).
- Rewrite C# loops and data structures for spatial and temporal locality: flattened arrays, loop interchange, tiling, contiguous structs instead of pointer chasing.
- Reproduce the memory mountain and read its ridges (cache levels) and slopes (stride, prefetching).

## Key concepts

**Locality** (CS:APP §6.2). *Temporal*: a recently used item is likely reused soon. *Spatial*: items near a recently used one are likely used soon. A stride-1 scan has perfect spatial locality; a stride-$k$ scan uses $1/k$ of each line it fetches (until $k$ exceeds a line).

**Hierarchy** (CS:APP §6.3). Each level caches blocks of the level below. Smaller and faster near the core, larger and slower away from it; DRAM is two orders of magnitude slower in latency than L1 (H&P ch 2 for figures; measure your own in the lab). L1 and L2 are usually per core, the last-level cache shared.

**Cache organization** (CS:APP §6.4). A cache is $(S, E, B, m)$: $S = 2^s$ sets, $E$ lines per set, $B = 2^b$ bytes per block, $m$-bit addresses; capacity $C = S \cdot E \cdot B$. An address splits into
$$\underbrace{t = m - s - b}_{\text{tag}} \;\big|\; \underbrace{s}_{\text{set index}} \;\big|\; \underbrace{b}_{\text{block offset}}.$$
$E = 1$: direct-mapped; $S = 1$: fully associative; otherwise $E$-way set-associative. Lines are 64 bytes on current x86-64 cores. Writes: write-back + write-allocate in practice.

**Miss classes.** *Cold* (first touch), *capacity* (working set larger than the cache), *conflict* (too many live blocks map to one set although the cache has room). Conflict misses appear with power-of-two strides: rows of length $2^k$ bytes map to the same few sets. Padding the row length breaks the aliasing.

**Hardware prefetching.** The core detects sequential and constant-stride streams and fetches ahead, hiding DRAM latency for regular scans. It cannot predict pointer chasing (`node = node.Next`), so linked structures pay the full latency per hop.

**TLB** (preview of unit 08). Address translation is cached in the TLB; *TLB reach* = entries $\times$ page size. Strides of a page or more miss the TLB as well as the cache.

**Misses per iteration for matrix multiply** (CS:APP §6.6.2). With 8-byte `double`s and $B$-byte lines, a row-wise stream misses $8/B$ times per access and a column-wise stream once per access (large $n$). The inner loop decides:
- `ijk`/`jik` (A row-wise, B column-wise): $1 + 8/B$ misses per iteration;
- `ikj`/`kij` (B and C row-wise): $16/B$;
- `jki`/`kji` (A and C column-wise): $2$.
With $B = 32$ (the book's assumption) this gives 1.25, 0.5 and 2.0; with $B = 64$, 1.125, 0.25 and 2.0. Same arithmetic, very different speed.

**Blocking / tiling** (CS:APP web aside MEM:BLOCKING, MIT L14). Process the matrices in $b \times b$ tiles so that the three tiles in use fit in cache: roughly $3 b^2 \cdot 8 \le C$ for the level you target. **Cache-oblivious** recursion (MIT L15) splits the problem in halves until it fits any cache, with no tuning constant.

**The memory mountain** (CS:APP §6.6.1). Read throughput as a function of working-set size (ridges = L1, L2, L3, DRAM) and stride (slopes of spatial locality; prefetching flattens the stride-1 edge).

**C# data structures and locality.**
- `T[]` of a primitive or struct: contiguous, the best case.
- `T[,]` (multi-dimensional): row-major and contiguous, but indexing goes through more general code with a bounds check per dimension; a flattened `T[]` with `i * n + j` is usually faster.
- `T[][]` (jagged): an array of references to separately allocated rows; each row is contiguous, but each row access is an extra load and the rows may be scattered.
- `List<MyClass>`: contiguous *references*; each element access is a dependent load to wherever the object lives (pointer chasing). `List<MyStruct>` or `MyStruct[]` stores the data inline (unit 07).
- `Dictionary<K,V>` and hash sets: random access by design; size them so the hot part fits in cache.

**Measuring.** `[HardwareCounters(HardwareCounter.CacheMisses)]` (Windows, elevated) or `perf stat -e cache-misses,L1-dcache-load-misses` (Linux). Cache sizes: `lscpu` (Linux), CPU-Z or `Get-CimInstance Win32_Processor | Select L2CacheSize, L3CacheSize` (Windows).

## Common pitfalls

- Benchmarking a working set that fits in L1 and generalizing to the production data size: always sweep sizes.
- Iterating `T[,]` with the first index in the inner loop (column order).
- Power-of-two matrix sizes (e.g. 1024 or 4096 doubles per row) in a tiled kernel: conflict misses; try $n + 8$ padding.
- Tiles too large for the target cache level, or tiled code that adds so much index arithmetic it becomes compute-bound.
- Replacing a `List<T>` of classes with a struct array but then storing references inside the struct (the pointer chasing is back).
- Measuring a "cold" scan after a warm-up that left the data in cache (or vice versa) without saying which one you measured.
- Reading a cache-size knee as exact: the OS, code and other data also occupy the caches.

## Code patterns

Flattened row-major matrix and the two loop orders:

```csharp
// C = A * B, all n x n, row-major in double[]
static void Ijk(double[] a, double[] b, double[] c, int n)
{
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
        {
            double sum = 0;
            for (int k = 0; k < n; k++) sum += a[i * n + k] * b[k * n + j];  // B column-wise
            c[i * n + j] = sum;
        }
}

static void Ikj(double[] a, double[] b, double[] c, int n)   // c must start zeroed
{
    for (int i = 0; i < n; i++)
        for (int k = 0; k < n; k++)
        {
            double r = a[i * n + k];
            Span<double> ci = c.AsSpan(i * n, n);
            ReadOnlySpan<double> bk = b.AsSpan(k * n, n);
            for (int j = 0; j < ci.Length; j++) ci[j] += r * bk[j];         // both row-wise
        }
}
```

Tiled `ikj` (tile size is a tuning knob; sweep it in the lab):

```csharp
static void IkjTiled(double[] a, double[] b, double[] c, int n, int t)
{
    for (int ii = 0; ii < n; ii += t)
    for (int kk = 0; kk < n; kk += t)
    for (int jj = 0; jj < n; jj += t)
        for (int i = ii; i < Math.Min(ii + t, n); i++)
            for (int k = kk; k < Math.Min(kk + t, n); k++)
            {
                double r = a[i * n + k];
                int jEnd = Math.Min(jj + t, n);
                for (int j = jj; j < jEnd; j++) c[i * n + j] += r * b[k * n + j];
            }
}
```

Memory-mountain kernel (working set `size` bytes, stride in elements; 4 accumulators to stay memory-bound, not latency-bound):

```csharp
static long Read(long[] data, int elems, int stride)
{
    long a0 = 0, a1 = 0, a2 = 0, a3 = 0;
    int i = 0, limit = elems - 4 * stride;
    for (; i < limit; i += 4 * stride)
    {
        a0 += data[i]; a1 += data[i + stride]; a2 += data[i + 2 * stride]; a3 += data[i + 3 * stride];
    }
    for (; i < elems; i += stride) a0 += data[i];
    return a0 + a1 + a2 + a3;
}
// MB/s = elems/stride * 8 bytes / time; warm the range once before timing.
```

## Self-check questions

1. A 32 KiB, 8-way cache with 64-byte lines and 48-bit addresses: what are $S$, $s$, $b$ and $t$?
2. Derive the misses per iteration of `jki` for doubles and 64-byte lines, and explain why it is the worst order.
3. Why does a matrix with 4096 `double`s per row cause conflict misses in a set-associative L1, and how does padding fix it?
4. Choose a tile size for the L2 of your CPU using $3b^2 \cdot 8 \le C$, then explain why the measured best may be smaller.
5. Why is iterating `List<Particle>` (a class) slower than `Particle[]` (a struct) even though both are "arrays"?
6. In the memory mountain, why does throughput drop with stride at a fixed size, and why does stride-1 stay high even in DRAM?
7. What is TLB reach for 64 entries of 4 KiB pages, and what access pattern exceeds it while still fitting in L2?
8. When is a jagged `double[][]` faster than a flattened `double[]`, if ever?
