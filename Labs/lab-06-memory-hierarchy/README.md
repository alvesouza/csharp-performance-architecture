# Lab 06 - The memory hierarchy and cache-friendly code

> **Unit** - `rules/06_memory-hierarchy.md` · **Deck** - `Aula/class-06/class-06-memory-hierarchy.pdf`
> **Code** - `Labs/Bench/Lab06/` · **Model** - CMU 15-213 L9-10 + cachelab; Cornell CS 3410 wk 9-10; MIT 6.172 L14

## Goal

(a) Draw your machine's memory mountain (CS:APP 6.6.1) in C#. (b) Make a matrix multiply
several times faster without changing its arithmetic, only its access order.

## Setup

- (a) `Bench/Lab06/MountainBenchmarks.cs`: read a `long[]` working set of size $W$ with stride
  $s$ (in elements), summing what is read. `[Params]` for $W$ (16 KB to 128 MB, powers of 2) and
  $s$ (1 to 16). Report read throughput in MB/s $= W_\text{bytes\ touched} / t$.
- (b) `Bench/Lab06/MatMulBenchmarks.cs`: $C = AB$ with $N = 1024$, matrices as flattened
  `double[]` (row-major, index `i * N + j`). Check every variant against the baseline with a
  tolerance.

## Tasks

1. Mountain: run the sweep, build the surface (or a family of curves, one per stride). Mark
   the plateaus and match them to L1/L2/L3/DRAM. Explain the stride slope with 64-byte lines:
   with 8-byte elements, a stride of 8 or more misses on every access.
2. `MatMulIjk` (baseline): textbook order, inner loop walks a column of B (stride $N$).
3. `MatMulIkj`: swap the loops so the inner loop walks rows of B and C (stride 1). Explain the
   miss rate per inner iteration of each order (CS:APP 6.6.2 analysis).
4. `MatMulTiledIkj`: block both outer loops; `[Params]` block size 16, 32, 64, 128. Pick the
   block size from your L1/L2 capacity: three $b \times b$ blocks of doubles must fit.
5. Compare the same ijk kernel on `double[,]` and on jagged `double[][]`; check bounds checks
   and address computation in the disassembly.
6. Optional: a pointer-chasing benchmark (a random cyclic permutation in an `int[]`, follow
   `i = next[i]`) to measure load-to-use latency per level, which the prefetcher cannot hide.

## Measurable target

- `MatMulTiledIkj` (best block size) >= 5x faster than `MatMulIjk` (Ratio <= 0.2).
- The mountain shows distinct L1, L2, L3 plateaus and the DRAM floor.
- Hardware dependency: cache sizes and associativity, line size, prefetchers, DRAM bandwidth.

## Deliverable

`REPORT.md` with the mountain plot, the matmul table (with block-size sweep) and the miss
analysis per loop order.

## Readings

CS:APP 3e 6.1-6.6; H&P 6e ch 2, App. B; Stallings 8e ch 4-5; Fog optimizing_cpp §10,
optimizing_assembly §11; Drepper, *What Every Programmer Should Know About Memory* §3, §6 (on disk); Bakhvalov 2e ch 8.
