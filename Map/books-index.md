---
tags: [map, cross-reference]
date: 2026-12-11
---
# Books Index

Book -> chapters -> units. Chapter numbers confirmed from the files in `Livros/` or from the
publisher TOCs recorded in the syllabus research (see [[Livros/BOOKS]] and
`.agent/notes/book-tocs.md`). Where a start page is given it is the **printed** page from the
book's TOC. Unit links go to the rule files.

# Bryant & O'Hallaron, *Computer Systems: A Programmer's Perspective*, 3e (2015)
#book/csapp
Sections verified from the publisher TOC. Backbone of CMU 15-213.

| Chapter / sections | Topic | Units |
|---|---|---|
| 1.9 | Important themes (Amdahl's law, concurrency and parallelism) | [[rules/01_measurement\|01]] |
| 2.1-2.4 | Information storage, integers, floating point | [[rules/02_data-representation\|02]] |
| 3.1-3.8 | Machine-level representation: data, control (3.6), procedures (3.7), arrays (3.8) | [[rules/03_machine-code-jit\|03]], [[rules/05_branch-prediction\|05]] (3.6) |
| 3.9 | Heterogeneous data structures (alignment) | [[rules/07_data-oriented-layout\|07]] |
| 4.4 | General principles of pipelining | [[rules/04_pipelines-ilp\|04]] |
| 5.1-5.12, 5.14 | Optimizing program performance (5.2 CPE, 5.7 modern processors, 5.8 unrolling, 5.9 parallelism, 5.11 limiting factors, 5.12 memory performance, 5.14 bottlenecks) | [[rules/01_measurement\|01]] (5.2), [[rules/04_pipelines-ilp\|04]], [[rules/05_branch-prediction\|05]] (5.11), [[rules/14_aot-profiling-capstone\|14]] (5.14) |
| 6.1-6.6 | Memory hierarchy: storage, locality, caches, cache-friendly code, impact of caches | [[rules/06_memory-hierarchy\|06]] |
| 7 | Linking | [[rules/14_aot-profiling-capstone\|14]] |
| 8 | Exceptional control flow (processes, signals) | [[rules/13_os-io-async\|13]] |
| 9.1-9.10 | Virtual memory, dynamic allocation (9.9), garbage collection (9.10) | [[rules/08_virtual-memory-allocation\|08]], [[rules/09_gc-internals\|09]] (9.10) |
| 10 | System-level I/O | [[rules/13_os-io-async\|13]] |
| 12.3-12.7 | Threads, semaphores (12.5), parallelism (12.6), other concurrency issues (12.7) | [[rules/11_multicore-memory-model\|11]], [[rules/12_lock-free\|12]] (12.5, 12.7) |

# Hennessy & Patterson, *Computer Architecture: A Quantitative Approach*, 6e (2017)
#book/hp

| Chapter | Topic | Units |
|---|---|---|
| 1 | Fundamentals of Quantitative Design and Analysis | [[rules/01_measurement\|01]] |
| 2 + App. B | Memory Hierarchy Design; Review of Memory Hierarchy | [[rules/06_memory-hierarchy\|06]] |
| 3 + App. C | Instruction-Level Parallelism; Pipelining | [[rules/04_pipelines-ilp\|04]], [[rules/05_branch-prediction\|05]] |
| 4 | Data-Level Parallelism in Vector, SIMD, and GPU Architectures | [[rules/10_simd-intrinsics\|10]] |
| 5 | Multiprocessors and Thread-Level Parallelism | [[rules/11_multicore-memory-model\|11]] |

# Stallings, *Computer Organization and Architecture*, 8e (2010)
#book/stallings

| Chapter | Topic | Units |
|---|---|---|
| 4-5 | Cache Memory; Internal Memory | [[rules/06_memory-hierarchy\|06]] |
| 7-8 | Input/Output; Operating System Support | [[rules/13_os-io-async\|13]] |
| 9 | Computer Arithmetic | [[rules/02_data-representation\|02]] |
| 12, 14 | Processor Structure and Function; ILP and Superscalar Processors | [[rules/04_pipelines-ilp\|04]], [[rules/05_branch-prediction\|05]] (14) |
| 17-18 | Parallel Processing; Multicore Computers | [[rules/11_multicore-memory-model\|11]] |

# Tanenbaum & Bos, *Modern Operating Systems*, 4e (2014)
#book/mos

| Chapter | Topic | Units |
|---|---|---|
| 2 | Processes and Threads | [[rules/11_multicore-memory-model\|11]], [[rules/13_os-io-async\|13]] |
| 3 | Memory Management | [[rules/08_virtual-memory-allocation\|08]] |
| 5 | Input/Output | [[rules/13_os-io-async\|13]] |
| 8 | Multiple Processor Systems | [[rules/11_multicore-memory-model\|11]] |
| 11 | Case Study 2: Windows 8 | [[rules/13_os-io-async\|13]] |

# Kusswurm, *Modern X86 Assembly Language Programming*, 2e (2018)
#book/kusswurm

| Chapter | Topic | Units |
|---|---|---|
| 1-3 | X86-64 Core Architecture; Core Programming | [[rules/03_machine-code-jit\|03]] |
| 4, 8, 12 | AVX; AVX2; AVX-512 | [[rules/10_simd-intrinsics\|10]] |
| 15 | Optimization Strategies and Techniques | [[rules/10_simd-intrinsics\|10]] |

# Agner Fog, optimization manuals (on-disk versions)
#book/fog

| Manual, section | Topic | Units |
|---|---|---|
| optimizing_cpp §8 | Optimizations in the compiler | [[rules/03_machine-code-jit\|03]] |
| optimizing_cpp §9 | Optimizing memory access | [[rules/06_memory-hierarchy\|06]] |
| optimizing_cpp §10 | Multithreading | [[rules/11_multicore-memory-model\|11]] |
| optimizing_cpp §11 | Out of order execution | [[rules/04_pipelines-ilp\|04]] |
| optimizing_cpp §12-13 | Vector operations; versions per instruction set | [[rules/10_simd-intrinsics\|10]] |
| optimizing_cpp §16 | Testing speed | [[rules/01_measurement\|01]] |
| optimizing_assembly §4 | ABI standards (calling conventions) | [[rules/03_machine-code-jit\|03]] |
| optimizing_assembly §11 | Optimizing memory access | [[rules/06_memory-hierarchy\|06]] |
| optimizing_assembly §13 | Vector programming | [[rules/10_simd-intrinsics\|10]] |
| optimizing_assembly §18 | Measuring performance | [[rules/01_measurement\|01]] |
| microarchitecture §2 + core chapter (§11 Skylake, §12 Ice/Tiger Lake, §13 Alder Lake, §22-24 Zen 1-4) | Out-of-order execution; per-core pipelines | [[rules/04_pipelines-ilp\|04]] |
| microarchitecture §3 | Branch prediction | [[rules/05_branch-prediction\|05]] |

# Fabian, *Data-Oriented Design* (2018)
#book/fabian

| Chapter (p.) | Topic | Units |
|---|---|---|
| 1 (p. 1) | Data-Oriented Design | [[rules/07_data-oriented-layout\|07]] |
| 4 (p. 87) | Component Based Objects | [[rules/07_data-oriented-layout\|07]] |
| 8 (p. 143) | Optimisations | [[rules/07_data-oriented-layout\|07]] |
| 9 (p. 175) | Helping the compiler | [[rules/07_data-oriented-layout\|07]] |
| 10 (p. 193) | Concurrency | [[rules/11_multicore-memory-model\|11]] |
| 15 (p. 277) | Hardware | [[rules/07_data-oriented-layout\|07]] |

# Kokosa, Nasarre, Gosse, *Pro .NET Memory Management*, 2e (2024)
#book/kokosa

| Chapter (p.) | Topic | Units |
|---|---|---|
| 2 (p. 37) | Low-Level Memory Management | [[rules/08_virtual-memory-allocation\|08]] |
| 3 (p. 77) | Memory Measurements | [[rules/01_measurement\|01]] |
| 4 (p. 131) | .NET Fundamentals | [[rules/07_data-oriented-layout\|07]] |
| 5 (p. 207) | Memory Partitioning | [[rules/08_virtual-memory-allocation\|08]] |
| 6 (p. 267) | Memory Allocation | [[rules/08_virtual-memory-allocation\|08]] |
| 7-10 (pp. 343-484) | GC Introduction; Mark; Plan; Sweep and Compact | [[rules/09_gc-internals\|09]] |
| 11 (p. 485) | GC Flavors and Settings | [[rules/09_gc-internals\|09]] |
| 12 (p. 529) | Object Lifetime | [[rules/09_gc-internals\|09]] |
| 13 (p. 581) | Miscellaneous Topics | [[rules/07_data-oriented-layout\|07]] |
| 14 (p. 653) | Advanced Techniques | [[rules/08_virtual-memory-allocation\|08]] |
| 15 (p. 699) | Programmatical APIs | [[rules/09_gc-internals\|09]] |

# Watson, *Writing High-Performance .NET Code*, 2e (2018)
#book/watson
No printed page numbers (ebook).

| Chapter | Topic | Units |
|---|---|---|
| 1 | Performance Measurement and Tools | [[rules/01_measurement\|01]] |
| 2 | Memory Management | [[rules/08_virtual-memory-allocation\|08]], [[rules/09_gc-internals\|09]] |
| 3 | JIT Compilation | [[rules/03_machine-code-jit\|03]], [[rules/14_aot-profiling-capstone\|14]] |
| 4 | Asynchronous Programming | [[rules/11_multicore-memory-model\|11]], [[rules/13_os-io-async\|13]] |
| 5 | General Coding and Class Design | [[rules/05_branch-prediction\|05]], [[rules/07_data-oriented-layout\|07]] |
| 6 | Using the .NET Framework (SIMD section) | [[rules/10_simd-intrinsics\|10]] |
| 8 | ETW Events | [[rules/14_aot-profiling-capstone\|14]] |

# Richter, *CLR via C#*, 4e (2012)
#book/richter

| Chapter | Topic | Units |
|---|---|---|
| 1-2 | The CLR's Execution Model; Building, Packaging, Deploying, and Administering Applications and Types | [[rules/03_machine-code-jit\|03]] (1), [[rules/14_aot-profiling-capstone\|14]] |
| 5 | Primitive, Reference, and Value Types | [[rules/02_data-representation\|02]], [[rules/07_data-oriented-layout\|07]] |
| 15 | Enumerated Types and Bit Flags | [[rules/02_data-representation\|02]] |
| 20 | Exceptions and State Management | [[rules/05_branch-prediction\|05]] |
| 21 | The Managed Heap and Garbage Collection | [[rules/09_gc-internals\|09]] |
| 26-27 | Thread Basics; Compute-Bound Asynchronous Operations | [[rules/11_multicore-memory-model\|11]] |
| 28 | I/O-Bound Asynchronous Operations | [[rules/13_os-io-async\|13]] |
| 29-30 | Primitive / Hybrid Thread Synchronization Constructs | [[rules/11_multicore-memory-model\|11]], [[rules/12_lock-free\|12]] |

# Alls, *High-Performance Programming in C# and .NET* (2022)
#book/alls

| Chapter | Topic | Units |
|---|---|---|
| 3 | Predefined Data Types and Memory Allocations | [[rules/07_data-oriented-layout\|07]] |
| 4 | Memory Management | [[rules/08_virtual-memory-allocation\|08]] |
| 5 | Application Profiling and Tracing | [[rules/01_measurement\|01]] |
| 8-9 | File and Stream I/O; Enhancing the Performance of Networked Applications | [[rules/13_os-io-async\|13]] |
| 14-15 | Multi-Threaded Programming; Parallel Programming | [[rules/11_multicore-memory-model\|11]] |
| 16 | Asynchronous Programming | [[rules/13_os-io-async\|13]] |

# Albahari, *C# 5.0 in a Nutshell* (2012, EPUB)
#book/albahari

| Chapter | Topic | Units |
|---|---|---|
| 12 | Disposal and Garbage Collection | [[rules/08_virtual-memory-allocation\|08]], [[rules/09_gc-internals\|09]] |
| 14 | Concurrency & Asynchrony | [[rules/11_multicore-memory-model\|11]], [[rules/13_os-io-async\|13]] |
| 15-16 | Streams and I/O; Networking | [[rules/13_os-io-async\|13]] |
| 22 | Advanced Threading | [[rules/11_multicore-memory-model\|11]], [[rules/12_lock-free\|12]] |
| 23 | Parallel Programming | [[rules/11_multicore-memory-model\|11]] |

# Wagner, *More Effective C#*, 2e (2017)
#book/wagner

| Items | Topic | Units |
|---|---|---|
| 3-5 | Value types (immutability, value vs reference, 0 as a valid state) | [[rules/07_data-oriented-layout\|07]] |
| 27-34 | Async (30: avoid thread allocations and context switches; 34: cache generalized async return types) | [[rules/13_os-io-async\|13]] |
| 35-42 | PLINQ, thread pool, locks | [[rules/11_multicore-memory-model\|11]] |

# Hejlsberg et al., *The C# Programming Language*, 4e (2010)
#book/hejlsberg

| Chapter (p.) | Topic | Units |
|---|---|---|
| 4 (p. 139) | Types | [[rules/02_data-representation\|02]] |
| 11 (p. 607) | Structs | [[rules/07_data-oriented-layout\|07]] |
| 18 (p. 709) | Unsafe Code (pointers, `fixed`, fixed-size buffers) | [[rules/10_simd-intrinsics\|10]] |
