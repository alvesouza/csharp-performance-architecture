---
tags: [map, plan]
date: 2026-12-11
status: self-study
---
# Class Plan - 14 units

Self-study course ([[Aula/COURSE]]). Programme, abbreviations and full readings:
[[rules/99_course_program]]. Books: [[Livros/BOOKS]], reverse index [[Map/books-index]]. How to
study: [[Map/study-guide]]. Lab conventions: [[Labs/README]].

Backbone keys: **CMU** = 15-213 Fall 2025 lecture; **CU** = Cornell CS 3410 Fall 2025 week;
**MIT** = 6.172 Fall 2018 lecture. Book abbreviations as in [[rules/99_course_program]].

## Overview

| # | Unit | Rules | Deck | Lab | Main reading | Model-course lecture | Lab target |
|---|---|---|---|---|---|---|---|
| 01 | Measurement and the performance model | [[rules/01_measurement\|rules]] | [[Aula/class-01/class-01-measurement.pdf\|deck]] | [[Labs/lab-01-measurement/README\|lab]] | CS:APP 1.9, 5.2; Wat ch 1 | MIT L1, L10; CMU L15 (part) | CoV < 3%; L1/L2/L3/DRAM knees |
| 02 | Data representation and bit-level tricks | [[rules/02_data-representation\|rules]] | [[Aula/class-02/class-02-data-representation.pdf\|deck]] | [[Labs/lab-02-data-representation/README\|lab]] | CS:APP 2.1-2.4 | CMU L2; CU wk 1-2; MIT L3 | SWAR popcount >= 4x naive |
| 03 | Machine code, calling conventions and the JIT | [[rules/03_machine-code-jit\|rules]] | [[Aula/class-03/class-03-machine-code-jit.pdf\|deck]] | [[Labs/lab-03-machine-code-jit/README\|lab]] | CS:APP 3.1-3.8; Wat ch 3 | CMU L3-6; CU wk 5-8; MIT L4-5, L9 | GDV + inlining; >= 2x vs PGO off |
| 04 | Pipelines, ILP and the code-optimization playbook | [[rules/04_pipelines-ilp\|rules]] | [[Aula/class-04/class-04-pipelines-ilp.pdf\|deck]] | [[Labs/lab-04-pipelines-ilp/README\|lab]] | CS:APP 4.4, 5.1-5.12 | CMU L15; MIT L2 | CPE within 1.5x of bound; 4x4 >= 3x combine1 |
| 05 | Branch prediction and control flow | [[rules/05_branch-prediction\|rules]] | [[Aula/class-05/class-05-branch-prediction.pdf\|deck]] | [[Labs/lab-05-branch-prediction/README\|lab]] | CS:APP 3.6, 5.11; Fog MA §3 | CMU L3-4; CU wk 6 | branch-free vs sorted branchy, measured and explained |
| 06 | The memory hierarchy and cache-friendly code | [[rules/06_memory-hierarchy\|rules]] | [[Aula/class-06/class-06-memory-hierarchy.pdf\|deck]] | [[Labs/lab-06-memory-hierarchy/README\|lab]] | CS:APP 6.1-6.6 | CMU L9-10; CU wk 9-10; MIT L14-15 | tiled ikj >= 5x ijk; mountain |
| 07 | Data-oriented layout and value types | [[rules/07_data-oriented-layout\|rules]] | [[Aula/class-07/class-07-data-oriented-layout.pdf\|deck]] | [[Labs/lab-07-data-oriented-layout/README\|lab]] | Fab ch 1, 4, 8, 9; Kok ch 4, 13 | CS:APP 3.9 | SoA vs class AoS, measured and explained; 0 B/frame |
| 08 | Virtual memory, allocators and allocation-free C# | [[rules/08_virtual-memory-allocation\|rules]] | [[Aula/class-08/class-08-virtual-memory-allocation.pdf\|deck]] | [[Labs/lab-08-virtual-memory-allocation/README\|lab]] | CS:APP 9.1-9.10; Kok ch 2, 5, 6, 14 | CMU L11-14; CU wk 3, 12; MIT L11-12 | -90% bytes; >= 2x |
| 09 | Garbage collector internals and tuning | [[rules/09_gc-internals\|rules]] | [[Aula/class-09/class-09-gc-internals.pdf\|deck]] | [[Labs/lab-09-gc-internals/README\|lab]] | Kok ch 7-12, 15 | CMU L14 (CS:APP 9.10) | GC time < 5%; gen2 -50% |
| 10 | SIMD, hardware intrinsics and unsafe code | [[rules/10_simd-intrinsics\|rules]] | [[Aula/class-10/class-10-simd-intrinsics.pdf\|deck]] | [[Labs/lab-10-simd-intrinsics/README\|lab]] | H&P ch 4; Kuss ch 4, 8, 12, 15 | MIT L1; CU wk 15 | Vector256 sum >= 6x scalar |
| 11 | Multicore, coherence and the .NET memory model | [[rules/11_multicore-memory-model\|rules]] | [[Aula/class-11/class-11-multicore-memory-model.pdf\|deck]] | [[Labs/lab-11-multicore-memory-model/README\|lab]] | CS:APP 12.3-12.7; H&P ch 5 | CMU L21-24; CU wk 13-14; MIT L6-8 | false sharing >= 3x; >= 70% efficiency |
| 12 | Lock-free synchronization and concurrent data structures | [[rules/12_lock-free\|rules]] | [[Aula/class-12/class-12-lock-free.pdf\|deck]] | [[Labs/lab-12-lock-free/README\|lab]] | CS:APP 12.5, 12.7; Rich ch 29 | MIT L16-17; CU A11; CMU L23 | SPSC ring vs ConcurrentQueue, measured and explained; 0 B/op |
| 13 | The OS, I/O and async | [[rules/13_os-io-async\|rules]] | [[Aula/class-13/class-13-os-io-async.pdf\|deck]] | [[Labs/lab-13-os-io-async/README\|lab]] | CS:APP ch 8, 10; Rich ch 28 | CMU L16-20; CU wk 10-11 | no starvation; >= 2x req/s; -80% alloc |
| 14 | Whole-program performance: linking, startup, AOT and profiling (capstone) | [[rules/14_aot-profiling-capstone\|rules]] | [[Aula/class-14/class-14-aot-profiling-capstone.pdf\|deck]] | [[Labs/lab-14-aot-profiling-capstone/README\|lab]] | CS:APP ch 7, 5.14; Wat ch 3, 8 | CMU L7; MIT L19-22 | >= 3x end-to-end; AOT startup <= 1/3 |

## Blocks and checkpoints

| Block | Units | Theme | Checkpoint |
|---|---|---|---|
| A | 01-05 | Measuring, and the core: data, JIT, pipeline, branches | mock exam A after unit 05 |
| B | 06-08 | Memory: caches, layout, virtual memory and allocation | mock exam B after unit 08 |
| C | 09-10 | Runtime and data parallelism: GC, SIMD | mock exam C after unit 10 |
| D | 11-14 | Concurrency, I/O and the whole program | capstone report + mock exam D |

## Dependencies

- [[rules/01_measurement|01]] -> every lab (method, BenchmarkDotNet conventions).
- [[rules/03_machine-code-jit|03]] -> [[rules/04_pipelines-ilp|04]] -> [[rules/05_branch-prediction|05]] (reading disassembly, then timing it).
- [[rules/06_memory-hierarchy|06]] -> [[rules/07_data-oriented-layout|07]] -> [[rules/10_simd-intrinsics|10]] (locality, then layout, then lanes).
- [[rules/08_virtual-memory-allocation|08]] -> [[rules/09_gc-internals|09]] (allocation before collection).
- [[rules/11_multicore-memory-model|11]] -> [[rules/12_lock-free|12]] -> [[rules/13_os-io-async|13]].
- All -> [[rules/14_aot-profiling-capstone|14]] (capstone uses units 04-13).

## Weekly schedule (16 weeks)

| Week | Unit |
|---|---|
| 1 | 01 Measurement and the performance model |
| 2 | 02 Data representation and bit-level tricks |
| 3 | 03 Machine code, calling conventions and the JIT |
| 4 | 04 Pipelines, ILP and the code-optimization playbook |
| 5 | 05 Branch prediction and control flow |
| 6 | 06 The memory hierarchy and cache-friendly code |
| 7 | 07 Data-oriented layout and value types |
| 8 | 08 Virtual memory, allocators and allocation-free C# |
| 9 | 09 Garbage collector internals and tuning |
| 10 | 10 SIMD, hardware intrinsics and unsafe code |
| 11 | 11 Multicore, coherence and the .NET memory model |
| 12 | 12 Lock-free synchronization and concurrent data structures |
| 13 | 13 The OS, I/O and async |
| 14-15 | 14 Whole-program performance (capstone, two weeks) |
| 16 | Buffer / block D mock exam |
