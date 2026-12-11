---
id: performance
title: Performance
tier: 2
applyTo: ""
skills: [plan-guard]
owner: repo-owner
---

## Non-negotiable

1. Measure before optimizing. A change justified by intuition rather than a profile is
   a guess, and guesses about performance are wrong at a famous rate.
   *Check:* the commit or PR cites a before/after number and the measurement method.

2. State the target. "Faster" is not a target; "p99 under 15 ms at 2k rps" is.
   *Why:* without a target, optimization has no stopping condition and consumes
   unbounded effort and complexity.

3. Benchmark harnesses control for warmup, JIT/tier-up, CPU frequency scaling, and
   run-to-run variance. Report a distribution, not a single number.
   *Check:* Criterion (Rust), BenchmarkDotNet (C#), `pytest-bench`/`timeit` with
   repeats (Python), Google Benchmark (C++), `tinybench`/`mitata` (JS).

4. Algorithmic complexity is settled before micro-optimization. Constant-factor work on
   an O(n²) loop is effort spent on the wrong axis.

## Prefer

5. Reduce work, then reduce allocation, then improve locality, then parallelize —
   in that order.
   *Why:* each step shrinks the problem the next one has to solve; parallelizing first
   just spends more cores on work you did not need to do.

6. Batch at boundaries. One query returning 1,000 rows beats 1,000 queries; one write
   of 1,000 records beats 1,000 writes. N+1 is the single most common real-world
   performance defect.
   *Check:* `sg -p 'for ($$$) { $$$ await $$$ }'` — audit every awaited call in a loop.

7. Struct-of-arrays over array-of-structs for numeric hot loops; contiguous storage
   over pointer-chasing. Cache misses dominate arithmetic on modern hardware.

8. Reuse buffers on hot paths — object pools, `ArrayPool<T>`, `bytes.Buffer` reuse,
   preallocated NumPy output arrays. Allocation is cheap; *garbage* is not.

9. Push the hot 5% into a fast language rather than micro-optimizing the slow one.
   Python → NumPy vectorization → Numba → Rust/C++ extension, in that order of
   escalation, only as far as the target requires.

10. Async only for I/O-bound work. CPU-bound work in an async context blocks the event
    loop and makes everything slower, including the thing you were trying to speed up.

11. Stream when the dataset does not fit comfortably in memory. Chunked iterators,
    `IAsyncEnumerable`, generators, backpressure-aware pipelines.

12. Cache with an explicit invalidation story and stampede protection (single-flight /
    request coalescing). A cache without an invalidation plan is a correctness bug
    scheduled for later.

## Avoid

13. Optimizing code that is not on the measured critical path.

14. Trading memory safety or correctness for speed without an explicit, documented,
    reviewed decision and a benchmark that justifies it.

15. Premature parallelism. Threads add synchronization cost, nondeterminism, and a new
    class of defects; a serial algorithm that fits in cache often wins.

16. `SELECT *`, unbounded result sets, and queries without an index-backed predicate.
    *Check:* `EXPLAIN`/`EXPLAIN ANALYZE` on every new query touching a large table.

17. String concatenation in a loop. Use a builder / join / `bytes.Buffer`.

18. Logging at debug level on a hot path, and log-message formatting that executes
    even when the level is disabled. Guard or use structured lazy formatting.

19. Reporting a benchmark from a debug build, a laptop on battery, or a single run.
