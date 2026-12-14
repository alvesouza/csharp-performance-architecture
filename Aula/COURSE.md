# Writing Efficient C#/.NET by Leveraging Computer Architecture - course page

Self-study course built on 2026-12-11 from the syllabus research in
`.agent/notes/syllabus-research.md` (every course below was checked on the web that day unless
marked otherwise). Unit x book map and missing books: `rules/99_course_program.md`. Plan with
links: `Map/class-plan.md`. How to study it: `Map/study-guide.md`.

- **Course:** Writing Efficient C#/.NET by Leveraging Computer Architecture (self-study, 14 units)
- **Objective:** write C# whose speed you can predict and explain from how the CPU, the caches,
  virtual memory, the cores and the OS work, and prove every claim with a measurement.
- **Platform:** C# on **.NET 10 LTS**, BenchmarkDotNet; .NET 11 (STS, released 2026-11-10) only
  for the newest JIT work. .NET 8 and 9 reached end of support on 2026-11-10.
- **Prerequisites:** fluent C#, basic data structures and complexity. No prior assembly.
- **Assessment (self-administered):** one lab report per unit (`Labs/lab-NN-<slug>/REPORT.md`)
  with its measurable target met or explained; block mock exams generated with `/exam-gen` in
  the style of `rules/00_estilo_avaliacao.md`; the capstone report (unit 14).

## Model courses

| Course | Term | Instructors | URL | What this course takes from it |
|---|---|---|---|---|
| CMU 15-213/15-513 *Introduction to Computer Systems* | Fall 2025 (year inferred: the page says only "Fall"; dates match 2025) | Phillip Gibbons, Seth Goldstein (15-213/513); Taha Khan (14-513) | <https://www.cs.cmu.edu/~213/schedule.html> | Primary sequence and reading map (every lecture lists CS:APP 3e sections); L15 Code Optimization; cachelab, malloclab |
| Cornell CS 3410 *Computer System Organization and Programming* | Fall 2025 | Giulia Guidi, Kevin Laeufer | <https://www.cs.cornell.edu/courses/cs3410/2025fa/> | Ivy League anchor: numbers/floats, ISA and calling convention, 3 weeks of caches, VM, threads, atomics, parallel programming; Cache Simulator and Concurrent Hash Table assignments |
| MIT 6.172 *Performance Engineering of Software Systems* | Fall 2018 (OCW) | Charles Leiserson, Julian Shun | <https://ocw.mit.edu/courses/6-172-performance-engineering-of-software-systems-fall-2018/> | Bentley rules, bit hacks, compiler limits, measurement and timing, storage allocation, cache-oblivious algorithms, synchronization without locks |
| Harvard CS 61 *Systems Programming and Machine Organization* | 2026 | Eddie Kohler | <https://cs61.seas.harvard.edu/> | Problem sets (Malloc, BinaryBomb, WeensyOS, Shell, Stdio, Flockchain). Schedule page returned HTTP 401: unverifiable |

Checked but not used as backbone: Brown CSCI 0300 (F25), Penn CIS 4710/5710 (Spring 2026,
schedule on Canvas), Princeton COS 217 (F25), Columbia CSEE 4824 (F25), MIT 6.1910 (schedule
behind login), CMU 18-447. MIT 6.172 is now 6.1060; no public 2025/26 calendar was found.

## .NET performance sources (no university course exists)

| Source | URL |
|---|---|
| Stephen Toub, *Performance Improvements in .NET 10* (2025-09-10) and *in .NET 11* (2026-09-15) | <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/>, <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/> |
| BenchmarkDotNet documentation | <https://benchmarkdotnet.org/articles/overview.html> |
| Book of the Runtime (BOTR) | <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr> |
| MS Learn: SIMD and hardware intrinsics | <https://learn.microsoft.com/en-us/dotnet/standard/simd> |
| dotnet/runtime vectorization guidelines | <https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/vectorization-guidelines.md> |
| MS Learn: GC fundamentals; workstation vs server; GC config | <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals>, <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/workstation-server-gc>, <https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector> |
| Maoni Stephens, *mem-doc* (.NET memory performance analysis) | <https://github.com/Maoni0/mem-doc> |
| MS Learn: dotnet-trace, dotnet-counters | <https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-trace>, <https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-counters> |
| PerfView | <https://github.com/microsoft/perfview> |
| MS Learn: Native AOT | <https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/> |
| *Pro .NET Memory Management* 2e companion site | <https://prodotnetmemory.com/> |

## Units

| # | Unit | Architecture concept | C#/.NET technique | Backbone | Lab target (summary) |
|---|---|---|---|---|---|
| 01 | Measurement and the performance model | latency/throughput, CPE, Amdahl, noise, warm-up | BenchmarkDotNet, tiered compilation, why `Stopwatch` loops lie | MIT L1, L10; CMU L15 | CoV < 3%; cache knees found |
| 02 | Data representation and bit-level tricks | two's complement, overflow, IEEE 754, shifts/masks | `checked`, `BitOperations`, numeric-type costs, bit hacks | CMU L2; CU wk 1-2; MIT L3 | SWAR >= 4x naive popcount |
| 03 | Machine code, calling conventions and the JIT | registers, frames, calling conventions, indirect calls | JIT disassembly, inlining, `sealed`, tiering, OSR, Dynamic PGO | CMU L3-6; CU wk 5-8; MIT L4-5, L9 | >= 2x from guarded devirtualization |
| 04 | Pipelines, ILP and the code-optimization playbook | pipelining, OoO, latency vs throughput bound | accumulators, unrolling, hoisting, bounds-check elimination | CMU L15; MIT L2 | CPE within 1.5x of bound |
| 05 | Branch prediction and control flow | predictors, misprediction penalty, `cmov` | branch-free code, tables vs `switch`, exceptions off the hot path | CMU L3-4; CU wk 6 | branch-free vs sorted branchy, measured and explained |
| 06 | The memory hierarchy and cache-friendly code | locality, lines, associativity, prefetch, TLB | traversal order, flattened arrays, tiling | CMU L9-10; CU wk 9-10; MIT L14-15 | tiled matmul >= 5x |
| 07 | Data-oriented layout and value types | headers, alignment, AoS vs SoA, indirection | `struct`, `readonly struct`, `in`, `[StructLayout]`, `[InlineArray]`, no boxing | Fabian; CS:APP 3.9 | SoA vs class AoS, measured and explained |
| 08 | Virtual memory, allocators and allocation-free C# | pages, TLB, reserve/commit, malloc design | `Span<T>`, `stackalloc`, pools, `string.Create`, UTF-8 | CMU L11-14; CU wk 3, 12; MIT L11-12 | -90% bytes, >= 2x |
| 09 | Garbage collector internals and tuning | generations, mark/plan/sweep/compact, card tables | LOH/POH, GC modes, DATAS, NoGC regions, pinning | CS:APP 9.10 | GC time < 5% |
| 10 | SIMD, hardware intrinsics and unsafe code | DLP, SSE/AVX2/AVX-512/NEON | `Vector<T>`, `Vector128/256/512`, intrinsics, `TensorPrimitives`, `unsafe` | MIT L1; CU wk 15 | >= 6x scalar sum |
| 11 | Multicore, coherence and the .NET memory model | MESI, false sharing, TSO vs weak ordering, NUMA | `Interlocked`, `Volatile`, padding, per-thread accumulation, `Lock` | CMU L21-24; CU wk 13-14; MIT L6-8 | >= 3x false-sharing penalty shown |
| 12 | Lock-free synchronization and concurrent data structures | CAS, ABA, progress guarantees, backoff | CAS loops, `SpinWait`, concurrent collections, Channels, SPSC ring | MIT L16-17; CU A11 | SPSC ring vs `ConcurrentQueue`, measured and explained |
| 13 | The OS, I/O and async | syscalls, interrupts, context switches, IOCP/epoll | async state machines, `ValueTask`, Pipelines, starvation | CMU L16-20; CU wk 10-11 | >= 2x req/s, no starvation |
| 14 | Whole-program performance: linking, startup, AOT and profiling (capstone) | linking/loading, I-cache, startup, sampling, PMU | JIT vs R2R vs Native AOT, trimming, PerfView, dotnet-trace | CMU L7; MIT L19-22 | >= 3x end-to-end; AOT startup <= 1/3 |

Each unit has: a deck `Aula/class-NN/class-NN-<slug>.pdf`, a rule file `rules/NN_<slug>.md`,
a lab `Labs/lab-NN-<slug>/`.

## Self-study cadence

One unit per week, about 8-10 hours: 16 weeks in total (units 01-13 one week each, the
capstone two weeks, one buffer week). Week-by-week table: `Map/class-plan.md`.

| Step | Time | What |
|---|---|---|
| 1. Read | 2-3 h | Main book sections of the unit (rule file header), then the deck |
| 2. Rules | 30 min | `rules/NN_<slug>.md`: key concepts and pitfalls; answer the self-check questions in writing |
| 3. Lab | 3-5 h | Predict first (write the expected ratio and why), then measure; `REPORT.md` |
| 4. Practice | 1-2 h | CS:APP / H&P practice problems for the unit (`/exercise-plan`), a quiz (`/quiz-gen`) |
| 5. Review | 30 min | Revisit the previous unit's self-check questions (spaced repetition) |

Block checkpoints: after units 05, 08, 10 and 14, a mock exam of the block (`/exam-gen`,
style in `rules/00_estilo_avaliacao.md`).

Order constraints: unit 01 first (every lab depends on its method). Units 04-06 in order. Unit
08 before 09. Unit 11 before 12. Unit 14 last.
