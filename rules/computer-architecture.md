---
id: computer-architecture
title: Computer architecture for software engineers
tier: 2
applyTo: "**/{kernel,simd,intrinsics,hotpath,numeric,codec}/**, **/*.{s,asm}, **/*{Simd,Intrinsic,Vectorized}*"
skills: [plan-guard]
owner: repo-owner
---

Read this when a hot path is already measured (`performance.md`) and the bottleneck is
the machine rather than the algorithm.

## Non-negotiable

1. **Quantify before optimizing, using Amdahl's law.** Speedup is bounded by
   `1 / ((1−p) + p/s)`. If the target is 20% of runtime, making it infinitely fast
   yields 1.25×.
   *Why:* it is the difference between a week well spent and a week spent on 3%.
   *Check:* the profile shows the fraction `p` before work starts.

2. **Memory is the bottleneck, not arithmetic.** Approximate costs: L1 ~1 ns, L2 ~4 ns,
   L3 ~15 ns, DRAM ~80–100 ns, NVMe ~50 µs, network ~0.5 ms.
   *Why:* a modern core retires several instructions per cycle and stalls hundreds of
   cycles on a DRAM miss. Optimizing arithmetic while thrashing cache is optimizing the
   wrong constant by 100×.

3. **Report benchmarks with the microarchitectural counters that explain them** —
   cache misses, branch mispredictions, IPC. A number without a mechanism is not a
   result you can act on.
   *Check:* `perf stat -e cache-misses,branch-misses,instructions,cycles`, VTune, or
   `dotnet-counters`.

4. **Never benchmark a debug build, on battery, or with a single run.** Report a
   distribution and pin CPU frequency where the platform allows.

## Prefer

5. **Sequential access over random.** The hardware prefetcher recognizes strides; it
   cannot help pointer chasing. A linear scan of an array often beats an "efficient"
   tree for n in the thousands.

6. **Cache-line awareness (64 bytes).** Pack hot fields together; keep the data a loop
   touches within a line. Align to 64 bytes for SIMD and for shared structures.

7. **Struct-of-arrays for bulk processing.** Iterating one field of a 64-byte struct in
   AoS wastes ~87% of every line fetched.

8. **`alignas(64)` / padding to separate fields written by different threads.** False
   sharing — two cores writing different variables in one cache line — silently
   serializes them and can be slower than a lock.
   *Check:* per-thread counters padded to a cache line, or aggregated at the end.

9. **Branchless code on unpredictable branches.** A mispredict costs ~15–20 cycles.
   `cmov`, arithmetic masks, and branch-free min/max win where the predictor cannot.
   On *predictable* branches the predictor is ~99% accurate and branchless loses.

10. **Sorting data to make branches predictable** before a filtering loop — often a
    larger win than removing the branch.

11. **SIMD via portable intrinsics or the compiler's autovectorizer** —
    `System.Numerics.Vector<T>`, `std::experimental::simd`, `std::simd`. Verify it
    actually vectorized (`-fopt-info-vec`, disassembly); do not assume.

12. **NUMA awareness on multi-socket machines**: allocate on the node that will use the
    memory, pin threads. A cross-socket access can cost 2× local DRAM.

13. **Reduce dependency chains** to expose instruction-level parallelism — multiple
    accumulators in a reduction loop let the out-of-order engine work ahead.

14. **Understand what the compiler already does.** Read the disassembly
    (Compiler Explorer) before hand-optimizing. Most "clever" source transformations are
    already performed, and some prevent better ones.

## Avoid

15. Assuming a cost model from another decade. Division is ~20–40 cycles and still
    slow; multiplication is ~3; a branch mispredict costs more than either. Measure.

16. `volatile` as a synchronization primitive. It is not a memory barrier in C/C++ and
    does not provide atomicity. Use `std::atomic` / `Interlocked` with an explicit
    ordering.

17. Assuming sequential consistency. Compilers and CPUs reorder; on ARM the reordering
    is aggressive enough that x86-tested lock-free code is frequently broken.

18. Hand-written assembly without a benchmark proving the compiler lost, and without a
    portable fallback. It blocks every future compiler improvement.

19. Optimizing for instruction count. IPC varies by an order of magnitude; fewer
    instructions that stall is slower.

20. Ignoring the tail. Vectorized loops need a scalar remainder; getting it wrong is a
    correctness bug that appears only for lengths not divisible by the vector width.

21. Multi-threading a memory-bandwidth-bound loop. If a single core already saturates
    bandwidth, more cores add contention and no throughput.
