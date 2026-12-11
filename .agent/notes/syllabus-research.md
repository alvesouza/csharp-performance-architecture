# Writing Efficient C#/.NET by Leveraging Computer Architecture: Syllabus Research

Compiled 2026-12-11. Every course and resource below was checked on the web on this date unless it is marked **[unverified]**. "Verified" means the page loaded and showed the stated detail. Where a page was behind a login or returned an error, that is stated.

Context on the .NET version: .NET 11 (C# 15, STS) shipped on 2026-11-10 ([.NET blog post](https://devblogs.microsoft.com/dotnet/?p=61205), [InfoQ](https://infoq.com/news/2026/11/dotnet-11-release)). .NET 10 is the current LTS. .NET 8 and 9 reached end of support on 2026-11-10 (per InfoQ). Target .NET 10 LTS for the labs, and use .NET 11 for anything that depends on new JIT work.

---

## 1. Backbone courses

### 1.1 Recommendation

| Role | Course | Why |
|---|---|---|
| **Primary sequence and reading map** | **CMU 15-213/15-513 Introduction to Computer Systems** (Fall 2025) | It is the course the CS:APP textbook was written for, and every lecture lists exact CS:APP 3e sections, so the book on disk maps one-to-one. It is the only verified schedule that gives a full lecture to **Code Optimization (CS:APP ch. 5)**, which is the core of this course. Not Ivy League, but stronger than every Ivy option for this purpose. |
| **Ivy League anchor (architecture side)** | **Cornell CS 3410 Computer System Organization and Programming** (Fall 2025) | Verified week-by-week schedule. Covers gates, CPU, ISA, calling conventions, 3 weeks of caches, virtual memory, threads, atomics, and parallel programming. Its assignments (cache simulator, concurrent hash table) translate directly into C# labs. It has no code-optimization unit, which is why 15-213 is the primary sequence. |
| **Performance-engineering layer** | **MIT 6.172 Performance Engineering of Software Systems** (OCW, Fall 2018) | The canonical course on making code fast. It covers the Bentley rules, bit hacks, compiler limits, measurement, allocators, cache-oblivious algorithms, and lock-free synchronization. Free on OCW. Its unit structure is the model for the C# labs. |
| Ivy League alternative | Harvard CS 61 (2026, Eddie Kohler) | It uses CS:APP3e and its problem sets (malloc, BinaryBomb, WeensyOS, shell, stdio cache, Flockchain) are excellent. The **dated schedule page returned HTTP 401**, so a week-by-week schedule is **unverifiable**. Use it as a source of problem sets. |

### 1.2 CMU 15-213 (Fall 2025). Verified
- URL: https://www.cs.cmu.edu/~213/schedule.html
- Instructors: Phillip Gibbons and Seth Goldstein (15-213/15-513); Taha Khan (14-513).
- Term: the page says "Fall" without a year. The dates (Mon Aug 25 lecture 1, final exam Dec 7) match the 2025 calendar, so this is **inferred** to be Fall 2025.

| Date | # | Topic | CS:APP 3e reading |
|---|---|---|---|
| Aug 25 | 1 | Overview | none |
| Aug 27 | 2 | Bits, Bytes, & Integers | 2.1-2.3 |
| Sep 1-10 | 3-6 | Machine Programming I-IV | 3.1-3.11 |
| Sep 15 | 7 | Linking | 7 |
| Sep 17 | 8 | Design and Debugging | 9.10-9.12 (as listed) |
| Sep 22 | 9 | The Memory Hierarchy | 6.1-6.3 |
| Sep 24 | 10 | Cache Memories | 6.4-6.7 |
| Sep 29 / Oct 1 | 11-12 | Virtual Memory: Concepts / Details | 9.1-9.6 / 9.7-9.8 |
| Oct 6 / Oct 8 | 13-14 | Dynamic Memory Allocation: Basic / Advanced | 9.9 / 9.10-9.12 |
| Oct 20 | | Midterm | |
| Oct 22 | 15 | **Code Optimization** | **5** |
| Oct 27 / 29 | 16-17 | Processes; Exceptional Control Flow | 8.1-8.4 / 8.5-8.8 |
| Nov 5 | 18 | System-Level I/O and File Systems | 10 |
| Nov 10-12 | 19-20 | Network Programming I-II | 11.1-11.6 |
| Nov 17 | 21 | Concurrent Programming | 12.1-12.3 |
| Nov 19 / 24 | 22-23 | Synchronization: Basic / Advanced | 12.4-12.5.3 / 12.5.4-5, 12.7-8 |
| Dec 1 | 24 | Thread-Level Parallelism | 12.6 |
| Dec 3 | 27 | Frontiers of Computing | none |

Labs: cprogramminglab, datalab, bomblab, attacklab, **cachelab**, **malloclab**, tshlab, proxylab, sfslab.

### 1.3 Cornell CS 3410 (Fall 2025). Verified
- URL: https://www.cs.cornell.edu/courses/cs3410/2025fa/
- Instructors: Giulia Guidi and Kevin Laeufer. Mon/Wed 1:25-2:40pm. No textbook is listed; the course uses its own online notes.

| Wk | Topics |
|---|---|
| 1 | Intro; Numbers; C intro |
| 2 | Float; Types |
| 3 | Arrays & Pointers; Heap & Allocation |
| 4 | Gates & Logic; State |
| 5 | FemtoProc/CPU; ISAs, RISC-V |
| 6 | RISC-V data transfer & control flow |
| 7-8 | RISC-V calling convention (1, 2, review) |
| 9-10 | **Caches 1-3**; Processes |
| 11 | System calls 1-2 |
| 12 | **Virtual Memory 1-2** |
| 13 | **Threads; Atomicity & Synchronization** |
| 14 | **Parallel Programming** |
| 15 | Memory Safety; Parallel programming with maps & reductions |
| 16 | Review |

Assignments: Printf, Minifloat, Huffman, CPU Simulator, Assembly, Assembly Functions, Buffer Overflow, **Cache Simulator**, Shell, **Concurrent Hash Table**, Raycasting (optional).

### 1.4 MIT 6.172 (OCW Fall 2018). Verified
- URL: https://ocw.mit.edu/courses/6-172-performance-engineering-of-software-systems-fall-2018/ (lecture slides: `.../pages/lecture-slides/`)
- Instructors: Charles Leiserson and Julian Shun. No required textbook. Grading: weekly homeworks, quizzes, and Projects 1-4.
- Lectures: 1 Intro & Matrix Multiplication · 2 Bentley Rules for Optimizing Work · 3 Bit Hacks · 4 Assembly Language and Computer Architecture · 5 C to Assembly · 6 Multicore Programming · 7 Races and Parallelism · 8 Analysis of Multithreaded Algorithms · 9 What Compilers Can and Cannot Do · 10 Measurement and Timing · 11 Storage Allocation · 12 Parallel Storage Allocation · 13 The Cilk Runtime System · 14 Caching and Cache-Efficient Algorithms · 15 Cache-Oblivious Algorithms · 16 Nondeterministic Parallel Programming · 17 Synchronization Without Locks · 18 DSLs and Autotuning · 19-20 Leiserchess · 21 Tuning a TSP Algorithm · 22 Graph Optimization · 23 High Performance in Dynamic Languages.
- The subject is now numbered 6.1060 (6.106) at MIT. I found no official public 2025/26 calendar for it. A site at https://software-performance-engineering.github.io/fall25 (instructor Xuhao Chen) showed up in search but returned 404 when fetched, so it is **unverifiable**.

### 1.5 Other candidates checked

| Course | Status | Notes |
|---|---|---|
| Harvard CS 61 | https://cs61.seas.harvard.edu/ (2026, Eddie Kohler). Units and psets verified. Schedule page returned 401 | Units: data representation, assembly, kernel, process control, storage, synchronization (threads/atomicity, critical sections, lock ordering, condvars), networking. Psets: Malloc, BinaryBomb, WeensyOS, Fork, Shell, Stdio, Flockchain. |
| Brown CSCI 0300 | https://cs.brown.edu/courses/csci0300/f25/ (Fall 2025). The page says it is not the current offering; the current one is at csci0300.github.io | Instructor (F25 syllabus per search): Nick DeMarinis. Earlier offerings were by Malte Schwarzkopf. Projects: Snake, DMalloc, **Caching I/O**, WeensyOS, Concurrent/Distributed Store. The page lists lecture notes without dates. |
| Penn CIS 4710/5710 | https://www.cis.upenn.edu/~cis5710/spring2026/ (Joe Devietti, Spring 2026). Schedule is **on Canvas, so unverifiable** | Pipelined RISC-V in SystemVerilog, branch prediction, caches, VM, superscalar/OoO, multicore. Text: Patterson & Hennessy COD RISC-V ed. Hardware-design focus, which is less useful for C#. |
| Princeton COS 217 | https://www.cs.princeton.edu/courses/archive/fall25/cos217/ (Fall 2025, Jaswinder Pal Singh) | The weekly topic list is not on the page. Texts: King *C Programming*, Pyeatt & Ughetta *ARM 64-bit Assembly*. |
| Columbia CSEE 4824 | https://www.cs.columbia.edu/education/courses/course/CSEEW4824-001/38664/ (Fall 2025, Simha Sethumadhavan) | Listing only. No public schedule found. |
| MIT 6.004 / 6.1910 | https://6191.mit.edu/ (Spring 2026). Schedule is behind a login | Computation Structures (RISC-V, pipelining, caches, VM, OS). |
| CMU 18-447 | https://courses.ece.cmu.edu/18447. No public current schedule found | The classic computer-architecture follow-on. |

---

## 2. .NET performance material (courses, workshops, reference)

No university course on .NET performance was found. The authoritative material is from Microsoft and practitioners.

| Resource | URL | Status / notes |
|---|---|---|
| Stephen Toub, *Performance Improvements in .NET 11* (2026-09-15) | https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/ | Verified. Sections visible: Benchmarking Setup; JIT → Deabstraction, Runtime Async, Bounds Checks; more follow (the page is very long). |
| Stephen Toub, *Performance Improvements in .NET 10* (2025-09-10) | https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/ | Verified. The earlier yearly posts (.NET 8: 2023-09-13, .NET 9: 2024-09-12) are listed under https://devblogs.microsoft.com/dotnet/author/toub |
| BenchmarkDotNet docs | https://benchmarkdotnet.org/articles/overview.html | Verified. Covers jobs, params, baselines, MemoryDiagnoser, ThreadingDiagnoser, InliningDiagnoser. Diagnosers page: https://benchmarkdotnet.org/articles/configs/diagnosers.html **[not fetched]** (DisassemblyDiagnoser, HardwareCounters). |
| dotnet/performance microbenchmark design guidelines (Adam Sitnik) | https://github.com/dotnet/performance/blob/main/docs/microbenchmark-design-guidelines.md | **[unverified URL]** |
| Adam Sitnik's blog | https://adamsitnik.com/ | **[unverified URL]** |
| MS Learn: Use SIMD and hardware intrinsics in .NET | https://learn.microsoft.com/en-us/dotnet/standard/simd | Verified (updated 2026-07-21). Covers Vector<T>, Vector64/128/256/512, hardware intrinsics, TensorPrimitives. |
| dotnet/runtime vectorization guidelines | https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/vectorization-guidelines.md | Verified. |
| Book of the Runtime (BOTR) | https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr | Verified. Key chapters: `garbage-collection.md`, `threading.md`, `type-system.md`, `clr-abi.md`, `vectors-and-intrinsics.md`, `readytorun-overview.md`, `runtime-async-codegen.md`. |
| MS Learn: Fundamentals of garbage collection | https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals | Verified. Covers generations, LOH (85,000 B threshold), phases, workstation vs server links. |
| MS Learn: Workstation vs server GC | https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/workstation-server-gc | Linked from the page above. |
| MS Learn: GC runtime config | https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector | Linked from the GC fundamentals page. |
| Maoni Stephens, *mem-doc* (.NET memory performance analysis) | https://github.com/Maoni0/mem-doc | Verified. Main doc: `doc/.NETMemoryPerformanceAnalysis.md`, plus talk slides (Pinning, GC optimizations, memory-leak diagnostics). Written by the .NET GC architect. |
| MS Learn: dotnet-trace | https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-trace | Verified (updated 2026-10-21). Profiles `dotnet-common`, `dotnet-sampled-thread-time`, `gc-verbose`, `gc-collect`. `collect-linux` uses perf_events on Linux kernel 6.4+ and .NET 10+. |
| MS Learn: dotnet-counters | https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-counters | Same docs set as dotnet-trace; this page itself was not fetched. |
| PerfView | https://github.com/microsoft/perfview | Verified. Video tutorial series (Vance Morrison): http://channel9.msdn.com/Series/PerfView-Tutorial (linked from the repo; Channel 9 is archived, so check that it still plays). |
| MS Learn: Native AOT | https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/ | Verified (updated 2026-12-03). Lists limitations, analyzers, and platform tables. |
| Konrad Kokosa et al., *Pro .NET Memory Management* 2e companion site | https://prodotnetmemory.com/ | Verified (chapter list). |
| Konrad Kokosa, *.NET GC FAQ* (Leanpub) | https://leanpub.com/netgcfaq | Verified listing. Complements the book. |
| Konrad Kokosa, ".NET Memory Expert" video course | https://dotnetmemoryexpert.com/ | **[unverified]**. Its existence (about 42 hours of material) is known only from a DEV Community post: https://dev.to/ew6lina/42-hours-of-talking-about-net-memory-management-why-2l9c. Pricing and current status are unknown. |
| Konrad Kokosa, "Deep dive into the .NET GC" (conference talk) | https://sessionize.com/s/konrad-kokosa/deep-dive-into-the-.net-gc/21769 | Abstract verified. Covers allocation contexts, heap balancing, plugs and gaps, concurrent mark/sweep. |

---

## 3. Book chapter map (what could be confirmed)

The books were not found on disk by a filename search of `D:\` and the user profile (they may be stored under other names). Chapter numbers come from publisher or library TOCs.

| Book | TOC status | Chapters used |
|---|---|---|
| **Bryant & O'Hallaron, CS:APP 3e (2015)** | **Verified, with section numbers**, from the publisher TOC PDF https://csapp.cs.cmu.edu/3e/pieces/preface3e.pdf | 2 Data rep (2.1-2.4); 3 Machine-level (3.6 Control, 3.7 Procedures, 3.8 Arrays, 3.9 Heterogeneous data, 3.11 FP); 4 Processor arch (4.4 Pipelining principles); **5 Optimizing performance** (5.1 Compiler limits, 5.7 Modern processors, 5.8 Unrolling, 5.9 Parallelism, 5.11 Limiting factors, 5.12 Memory performance, 5.14 Bottlenecks); **6 Memory hierarchy** (6.2 Locality, 6.4 Caches, 6.5 Cache-friendly code, 6.6 Impact of caches); 7 Linking; 8 ECF; **9 VM** (9.6 Translation, 9.9 Dynamic allocation, 9.10 Garbage collection); 10 I/O; **12 Concurrency** (12.3 Threads, 12.5 Semaphores, 12.6 Parallelism, 12.7 Other issues). |
| CS:APP 2e (2010) | Same 12 chapter titles **[section numbers not checked]**. 2e is IA32-first, with x86-64 confined to a late section of ch. 3 | Use 2e only as a backup, cited at chapter level. |
| **Hennessy & Patterson, CA:AQA 6e (2017)** | Chapters verified via the Elsevier listing (search) | 1 Fundamentals of Quantitative Design; **2 Memory Hierarchy Design**; **3 ILP**; **4 DLP in Vector, SIMD, GPU**; **5 Multiprocessors & TLP**; 6 Warehouse-Scale; 7 Domain-Specific Architectures; App. A ISA, **B Review of Memory Hierarchy**, **C Pipelining**. The solutions manual is instructor-only; use it to check the end-of-chapter exercises for chs 2-5. |
| **Stallings, COA 8e (2010)** | **Verified** (InformIT TOC) | **4 Cache Memory**; 5 Internal Memory; 7 I/O; 8 OS Support; 9 Computer Arithmetic; **12 Processor Structure and Function**; 13 RISC; **14 ILP and Superscalar Processors**; **17 Parallel Processing**; **18 Multicore Computers**. |
| **Tanenbaum & Bos, MOS 4e (2014)** | **Verified** (InformIT) | **2 Processes and Threads** (IPC, scheduling); **3 Memory Management** (VM, paging); 5 I/O; 8 Multiple Processor Systems; **11 Case Study 2: Windows 8** (processes/threads, memory management). |
| **Agner Fog manuals** | Verified versions at https://www.agner.org/optimize/: optimizing_cpp (2026-09-10), optimizing_assembly (2025-12-18), microarchitecture (2026-05-23), instruction_tables (2025-09-20) | Cited by **topic**, because section numbers change between versions: optimizing_cpp → memory access, multithreading, out-of-order execution, vector operations; microarchitecture → branch prediction and the pipeline of each core family; instruction_tables → latency/throughput for the labs. |
| **Kusswurm, *Modern X86 Assembly Language Programming* 2e** | **Verified** (Springer Professional). Note: Apress lists it as **2018** (ISBN 978-1-4842-4062-5), not 2019 | 1 X86-64 Core Architecture; 2-3 Core Programming; **4 AVX**; 5-7 AVX scalar FP / packed FP / packed int; **8 AVX2**; 9-11 AVX2 FP / int / extended; **12 AVX-512**; 13-14 AVX-512 FP / int; **15 Optimization Strategies and Techniques**; 16 Advanced Programming. |
| **Fabian, *Data-Oriented Design* (2018)** | **Verified**. Free online at https://www.dataorienteddesign.com/dodbook/ | 1 Data-Oriented Design; 2 Relational Databases; 3 Existential Processing; 4 Component Based Objects; 5 Hierarchical LOD; 6 Searching; 7 Sorting; **8 Optimisations**; **9 Helping the compiler**; 10 Maintenance and reuse; 11 What's wrong? (numbered by order on the page). |
| **Kokosa, Nasarre, Gosse, *Pro .NET Memory Management* 2e (Apress, Oct 2024)** | Verified via the companion site and Springer listings | 1 Basic Concepts; **2 Low-Level Memory Management** (hardware/OS); 3 Memory Measurements; **4 .NET Fundamentals** (type system, value vs reference); **5 Memory Partitioning** (SOH/LOH, generations, segments/regions); **6 Memory Allocation**; **7 GC Introduction**; **8 Mark Phase**; **9 Plan Phase**; **10 Sweep and Compact**; **11 GC Flavors**; 12 lifetime management (exact title garbled in the listing **[verify]**); **13 Miscellaneous Topics** (managed pointers, structs, ref structs); **14 (Really) Advanced Techniques** (Span, Memory); 15 Programmatical APIs (GC class, ClrMD). |
| **Watson, *Writing High-Performance .NET Code* 2e (April 2018)** | **Partial**. Ch 5 "General Coding and Class Design" verified at https://www.writinghighperf.net/. The author's blog cites ch 2 for allocation and ch 4 for memory barriers. The rest is **inferred from the 1e structure [verify against the free sample TOC]** | 1 Performance Measurement and Tools; 2 Memory Management/GC; 3 JIT Compilation; 4 Asynchronous Programming; 5 General Coding and Class Design; 6 Using the .NET Framework; 7 Performance Counters; 8 ETW Events; 9 Code Safety and Analysis; 10 Building a Performance-Minded Team. |
| **Richter, *CLR via C#* 4e (2012)** | **Verified** (InformIT) | **1 CLR's Execution Model**; 4 Type Fundamentals; **5 Primitive, Reference, and Value Types**; 12 Generics; 14 Strings; 16 Arrays; **21 Managed Heap and GC**; **26 Thread Basics**; **27 Compute-Bound Async**; **28 I/O-Bound Async**; **29 Primitive Thread Sync Constructs**; **30 Hybrid Thread Sync Constructs**. |
| **Alls, *High-Performance Programming in C# and .NET* (Packt 2022)** | Retailer TOC via search (16 chapters; Packt's "22" probably counts parts and front/back matter) **[verify]** | 2 C# Interoperability; **3 Predefined Data Types and Memory Allocations**; **4 Memory Management**; **5 Application Profiling and Tracing**; 6 .NET Collections; 7 LINQ Performance; 8 File and Stream I/O; 9 Networked Apps; 11 Benchmarking Data Access; 13 Distributed Systems; **14 Multi-Threaded**; **15 Parallel**; **16 Async**. |
| **Albahari, *C# 5.0 in a Nutshell* (2012)** | Partial. Ch 12 "Disposal and Garbage Collection" and ch 14 "Concurrency & Asynchrony" verified. Ch 13 Diagnostics, 22 Advanced Threading, 23 Parallel Programming, 25 Native & COM Interop are **[unverified numbering]** | 12, 13, 14, 22, 23, 25. |
| **Wagner, *More Effective C#* 2e (2017)** | **Verified** (InformIT) | Items 3-5 (value types); 27-34 (async: 30 "Use Async Methods to Avoid Thread Allocations and Context Switches", 34 "Cache Generalized Async Return Types"); 35-42 (parallel/locks). |
| **Hejlsberg et al., *The C# Programming Language* 4e (2010)** | **Verified** (InformIT) | **11 Structs**; 12 Arrays; **18 Unsafe Code** (18.7 Fixed-Size Buffers; fixed statement; pointer types). `volatile` is not a TOC entry; it is described among the field declarations in ch 10 Classes **[section number unverified]**. |

---

## 4. Merged syllabus (14 units)

Lab conventions: BenchmarkDotNet on .NET 10 LTS (and .NET 11 where noted), Release build, `[MemoryDiagnoser]` always on, `[DisassemblyDiagnoser]` whenever the code generation is the subject. Record the CPU model (`lscpu` or CPU-Z), because every target below depends on the hardware. Report each result as the ratio against a baseline method in the same run, never as an absolute time.

Backbone keys: **CMU** = 15-213 F25 lecture number · **CU** = Cornell 3410 FA25 week · **MIT** = 6.172 F18 lecture · **H61** = Harvard CS 61 unit/pset.

### Unit 1: Measurement and the performance model
- **Architecture concept:** CPE/latency/throughput, Amdahl's law, sources of noise (frequency scaling, turbo, SMT, interrupts), warm-up.
- **C# technique:** BenchmarkDotNet (jobs, baselines, params, statistics); tiered compilation and warm-up; why `Stopwatch` loops lie.
- **Backbone:** MIT L1, L10 (Measurement and Timing); CMU L15 (part).
- **Readings:** CS:APP 3e 1.9, 5.2; H&P 6e ch 1; Watson 2e ch 1; Alls ch 5; BenchmarkDotNet docs; Akinshin *Pro .NET Benchmarking* (gap book).
- **Lab:** Benchmark summing an `int[]` across sizes 4 KB → 1 GB. Plot ns/element against size. **Target:** run-to-run coefficient of variation < 3%, with the L1/L2/L3/DRAM knees identified and matched to the CPU's published cache sizes.

### Unit 2: Data representation and bit-level tricks
- **Architecture concept:** two's complement, overflow, IEEE 754, shifts and masks.
- **C# technique:** `checked`/`unchecked`; `BitOperations` (PopCount, LeadingZeroCount, RotateLeft); `Half`, `float` vs `double` vs `decimal` cost; branch-free bit hacks.
- **Backbone:** CMU L2; CU wk 1-2 (Numbers, Float, Minifloat); MIT L3 (Bit Hacks); H61 data representation.
- **Readings:** CS:APP 3e ch 2 (2.1-2.4); Stallings 8e ch 9; Richter ch 5; Hejlsberg ch 4 (Types).
- **Lab:** Implement naive popcount, the Kernighan loop, a SWAR bit-hack version, and `BitOperations.PopCount` over a 1M-element `ulong[]`. **Target:** the SWAR version ≥ 4x the naive loop; explain from the disassembly why `BitOperations` wins (it compiles to a single `popcnt`).

### Unit 3: Machine code, calling conventions and the JIT
- **Architecture concept:** x86-64/Arm64 registers, stack frames, calling conventions, indirect calls.
- **C# technique:** reading JIT output (`DOTNET_JitDisasm`, `[DisassemblyDiagnoser]`); inlining (`AggressiveInlining`); `sealed` and devirtualization; tiered compilation, OSR, Dynamic PGO (on by default since .NET 8); .NET 11 deabstraction.
- **Backbone:** CMU L3-6; CU wk 5-8 (ISA, RISC-V, calling convention); MIT L4-5, L9 (What compilers can and cannot do); H61 assembly + BinaryBomb.
- **Readings:** CS:APP 3e 3.1-3.8; Kusswurm 2e ch 1-3; Fog optimizing_assembly (calling conventions, function calls); Richter ch 1; Watson ch 3; BOTR `clr-abi.md`; Toub .NET 10/11 (JIT sections).
- **Lab:** Make a hot loop call through an interface. Compare: not sealed with PGO off (`DOTNET_TieredPGO=0`), sealed, and PGO on. **Target:** show guarded devirtualization plus inlining in the disassembly, and ≥ 2x speedup over the PGO-off baseline.

### Unit 4: Pipelines, ILP and the code-optimization playbook
- **Architecture concept:** pipelining, superscalar out-of-order cores, latency vs throughput bound, loop-carried dependencies, reorder buffer.
- **C# technique:** multiple accumulators and unrolling; hoisting invariants; removing redundant memory references (`ref` locals, `Span<T>`); bounds-check elimination patterns (`for (i = 0; i < span.Length; i++)`), `Unsafe.Add`/`MemoryMarshal.GetReference` when that pattern doesn't apply.
- **Backbone:** CMU L15 (Code Optimization); MIT L2 (Bentley rules).
- **Readings:** CS:APP 3e 4.4, **5.1-5.12**; H&P 6e ch 3 + App. C; Stallings 8e ch 12, 14; Fog microarchitecture (the pipeline of your core) + instruction_tables; Bakhvalov (gap book).
- **Lab:** Port CS:APP's `combine1`→`combine6` (sum/product of `double[]`) to C#. **Target:** measured CPE within 1.5x of the throughput bound predicted from Fog's instruction tables; the 4×4 unrolled version ≥ 3x `combine1`.

### Unit 5: Branch prediction and control flow
- **Architecture concept:** dynamic predictors, misprediction penalty (~15-20 cycles on modern cores), conditional moves.
- **C# technique:** branch-free selection (`Math.Min/Max`, comparison→mask arithmetic, the JIT's `cmov` generation), lookup tables vs `switch`, sorting/partitioning data first, the cost of exceptions on hot paths.
- **Backbone:** CMU L3-4 (control); CU wk 6.
- **Readings:** CS:APP 3e 3.6, 5.11; H&P 6e ch 3; Stallings 8e ch 14; Fog microarchitecture (branch prediction chapter for your CPU); Watson 2e ch 5.
- **Lab:** Classic "sum elements ≥ 128" over random vs sorted `byte[]`. **Target:** measure the misprediction rate with `[HardwareCounters(HardwareCounter.BranchMispredictions)]` (Windows, admin) or `perf stat` (Linux); the branch-free version runs within 10% of the sorted case on random data.

### Unit 6: The memory hierarchy and cache-friendly code
- **Architecture concept:** locality, 64-byte lines, associativity and conflict misses, hardware prefetch, TLB reach, the memory mountain.
- **C# technique:** row- vs column-major traversal; flattened `T[]` over `T[,]` and jagged arrays; loop tiling/blocking; avoiding pointer chasing (`List<SomeClass>` vs struct arrays); `Span2D`-style indexing.
- **Backbone:** CMU L9-10 + cachelab; CU wk 9-10 (Caches 1-3, Cache Simulator); MIT L14-15; H61 Stdio pset (caching I/O).
- **Readings:** CS:APP 3e **6.1-6.6**; H&P 6e **ch 2** + App. B; Stallings 8e **ch 4**-5; Fog optimizing_cpp (memory access); Drepper (gap reading).
- **Lab:** (a) Reproduce the CS:APP memory mountain in C#. (b) Matrix multiply N=1024 with `double[]`: ijk, ikj, and tiled ikj. **Target:** ikj+tiling ≥ 5x ijk; the mountain plot shows distinct L1/L2/L3 plateaus.

### Unit 7: Data-oriented layout and value types
- **Architecture concept:** object headers and method-table pointers, field alignment and padding, AoS vs SoA, the cost of indirection.
- **C# technique:** `struct` vs `class`, `readonly struct`, `in`/`ref readonly`, `record struct`, `[StructLayout]`, `[InlineArray]`, avoiding boxing (generic constraints, no `object`/non-generic interfaces on hot paths); ECS-style SoA.
- **Readings:** Fabian ch **1, 4, 8, 9**; Kokosa 2e **ch 4, 13**; Richter ch 5; Wagner items 3-5; Hejlsberg ch 11; Alls ch 3; CS:APP 3e 3.9 (alignment).
- **Lab:** Particle update loop (1M particles): `class` AoS → `struct` AoS → SoA (`float[] x, y, vx, vy`). **Target:** SoA ≥ 3x class-AoS throughput, and 0 B allocated per frame.

### Unit 8: Virtual memory, allocators and allocation-free C#
- **Architecture concept:** pages, TLB, reserve vs commit, malloc design (free lists, bump allocation, fragmentation).
- **C# technique:** the GC's bump-pointer allocation context; `Span<T>`/`ReadOnlySpan<T>`, `stackalloc`, `ref struct`; `ArrayPool<T>`, `MemoryPool<T>`, `ObjectPool<T>`; `Memory<T>` across `await`; `string.Create`, UTF-8 literals, `SearchValues`.
- **Backbone:** CMU L11-14 + malloclab; CU wk 3, 12 (Heap & Allocation, VM); MIT L11-12; H61 Malloc pset.
- **Readings:** CS:APP 3e **9.1-9.10**; MOS 4e **ch 3**; Kokosa 2e **ch 2, 5, 6, 14**; Watson ch 2; Alls ch 4; Albahari ch 12.
- **Lab:** Log-line parser: `string.Split` + `int.Parse(string)` vs `ReadOnlySpan<char>` + `MemoryExtensions.Split` + pooled buffers. **Target:** ≥ 90% fewer bytes allocated (MemoryDiagnoser) and ≥ 2x throughput.

### Unit 9: Garbage collector internals and tuning
- **Architecture concept:** generational hypothesis, mark/plan/sweep/compact, card tables and write barriers, stop-the-world vs background, heap per core.
- **C# technique:** gen0/1/2, LOH (≥ 85,000 B) and POH (`GC.AllocateArray(pinned: true)`), `GC.AllocateUninitializedArray`, workstation vs server vs DATAS, `GCHeapHardLimit` in containers, `GC.TryStartNoGCRegion`, cutting mid-life crises (gen1→gen2 survivorship), pinning costs.
- **Readings:** Kokosa 2e **ch 7-12, 15**; Richter **ch 21**; Watson ch 2; Albahari ch 12; MS Learn GC fundamentals, workstation/server, GC config; Maoni *mem-doc*; BOTR `garbage-collection.md`.
- **Lab:** A cache-churn simulator. Capture `dotnet-counters monitor` and `dotnet-trace collect --profile gc-verbose`, then open GCStats in PerfView. **Target:** cut "% time in GC" below 5% and gen2 count by ≥ 50% via layout and pooling changes; compare Workstation vs Server vs DATAS on throughput and peak working set.

### Unit 10: SIMD, hardware intrinsics and unsafe code
- **Architecture concept:** data-level parallelism, SSE/AVX2/AVX-512 and Arm NEON lane widths, masks, alignment, port pressure, frequency licences.
- **C# technique:** `Vector<T>`; `Vector128/256/512<T>` with `IsHardwareAccelerated`; `Avx2`/`Avx512F` intrinsics when needed; `TensorPrimitives`; `MemoryMarshal`, `Unsafe`, pointers/`fixed`/`unsafe`; scalar tail handling; the vectorized BCL (`IndexOf`, `SearchValues`).
- **Backbone:** MIT L1 (vectorized matmul); CU wk 15 (maps & reductions).
- **Readings:** H&P 6e **ch 4**; Kusswurm 2e **ch 4, 8, 12, 15**; Fog optimizing_cpp (vector operations); MS Learn SIMD; vectorization guidelines; BOTR `vectors-and-intrinsics.md`; Hejlsberg **ch 18** (unsafe, fixed-size buffers).
- **Lab:** Vectorize `Sum`, `Min/Max`, and "count occurrences of a byte" over L2-resident data. **Target:** ≥ 6x scalar for `int` sum with `Vector256`, plus a measured Vector512 vs Vector256 comparison on AVX-512 hardware; within 20% of `TensorPrimitives.Sum` / `span.Count`.

### Unit 11: Multicore, coherence and the .NET memory model
- **Architecture concept:** MESI coherence, false sharing, memory consistency (x86 TSO vs Arm weak ordering), atomics, NUMA.
- **C# technique:** `Thread`/`ThreadPool`/`Parallel.For` with range partitioning; `Interlocked`, `Volatile`, `Thread.MemoryBarrier`; padding to 64/128 bytes (`[StructLayout(Size=…)]`); `ThreadLocal<T>` and per-core accumulation; `lock` vs `System.Threading.Lock` (.NET 9+) vs `SpinLock`.
- **Backbone:** CMU L21-24; CU wk 13-14 (Threads, Atomicity, Parallel); MIT L6-8; H61 Synchronization 1-3.
- **Readings:** CS:APP 3e **12.3-12.7**; H&P 6e **ch 5**; Stallings 8e **ch 17-18**; MOS 4e ch 2, 8; Richter **ch 26-27, 29-30**; Albahari ch 14, 22-23; Wagner items 35-42; Alls ch 14-15; Watson ch 4; BOTR `threading.md`.
- **Lab:** Count events from N threads: shared `Interlocked.Increment`, an adjacent `long[]` slot per thread (false sharing), padded slots, and local-accumulate-then-merge. **Target:** demonstrate a ≥ 3x false-sharing penalty; the padded and local versions reach ≥ 70% parallel efficiency at all physical cores.

### Unit 12: Lock-free synchronization and concurrent data structures
- **Architecture concept:** CAS/LL-SC, ABA, progress guarantees, contention and backoff.
- **C# technique:** `Interlocked.CompareExchange` loops, `SpinWait`, `ConcurrentQueue`/`ConcurrentDictionary` internals, `System.Threading.Channels`, single-producer single-consumer ring buffers with `Volatile` reads and writes.
- **Backbone:** MIT L16-17 (Synchronization Without Locks); CU A11 Concurrent Hash Table; CMU L23.
- **Readings:** CS:APP 3e 12.5, 12.7; Richter ch 29; Herlihy & Shavit (gap book); Toub .NET 10/11 threading sections.
- **Lab:** SPSC ring buffer vs `ConcurrentQueue<T>` vs `Channel<T>` (bounded). **Target:** the SPSC ring ≥ 2x `ConcurrentQueue` throughput with 0 B per operation, and it passes a 10^8-operation stress test with sequence-number checks.

### Unit 13: The OS, I/O and async
- **Architecture concept:** system calls, interrupts, context switches, scheduling, I/O completion ports/epoll/io_uring, page cache.
- **C# technique:** async state machines and their allocations; `ValueTask`/`IValueTaskSource`; `ConfigureAwait(false)`; spotting thread-pool starvation; `System.IO.Pipelines`; `RandomAccess`; runtime async (.NET 11, as described in Toub's post; still evolving).
- **Backbone:** CMU L16-20; CU wk 10-11 (Processes, Syscalls); H61 Kernel/WeensyOS, Process control, Shell.
- **Readings:** CS:APP 3e **ch 8, 10**; MOS 4e **ch 2, 5, 11**; Stallings 8e ch 7-8; Richter **ch 28**; Watson ch 4; Wagner items 27-34; Alls ch 8-9, 16.
- **Lab:** A TCP line-echo server, first with `StreamReader` + sync-over-async, then with Pipelines + `ValueTask`. Load it with a client generator. **Target:** zero thread-pool starvation events (`dotnet-counters`: ThreadPool queue length stays near 0), ≥ 2x requests/s, allocations per request reduced ≥ 80%.

### Unit 14: Whole-program performance: linking, startup, AOT and profiling (capstone)
- **Architecture concept:** linking and loading, code size and I-cache, startup cost, sampling profilers and PMU counters.
- **C# technique:** JIT vs ReadyToRun vs Native AOT; trimming; Dynamic PGO; CPU sampling with PerfView, `dotnet-trace`, and `perf` + `collect-linux`; flame graphs; reading the event stream.
- **Backbone:** CMU L7 (Linking); MIT L19-22 (whole-program tuning projects).
- **Readings:** CS:APP 3e **ch 7**, 5.14; Richter ch 1-2; Watson ch 3, 8; MS Learn Native AOT, dotnet-trace; BOTR `readytorun-overview.md`; Toub .NET 10/11; Bakhvalov (gap book, ch. on profiling).
- **Lab (capstone):** Take a realistic tool, such as a JSON log aggregator over 1 GB. Apply profile → hypothesize → change → re-measure, using techniques from Units 4-13. **Targets:** ≥ 3x end-to-end throughput vs the naive version; Native AOT startup ≤ 1/3 of JIT startup and lower working set; a written report with before/after flame graphs.

---

## 5. Books to add (gaps)

| Book | Fills | Free? |
|---|---|---|
| **Andrey Akinshin, *Pro .NET Benchmarking*** (Apress, June 2019, ISBN 978-1-4842-4940-6). https://link.springer.com/978-1-4842-4940-6 | Statistics and methodology of .NET benchmarking, by the BenchmarkDotNet maintainer. No book on the list covers measurement rigorously. | **No** (possibly through an institutional Springer/O'Reilly subscription). |
| **Denis Bakhvalov, *Performance Analysis and Tuning on Modern CPUs*, 2e** (Nov 2024). https://github.com/dendibakh/perf-book | PMU counters, Top-Down Microarchitecture Analysis, CPU front-end/back-end bottlenecks. Bridges H&P and the real profilers. | **Yes**. The author posted the PDF on GitHub in Dec 2024 (per his blog https://easyperf.net/blog/2024/11/11/Book-Updates-Errata). |
| **Patterson & Hennessy, *Computer Organization and Design*** (RISC-V 2e, 2020 / ARM ed.). https://shop.elsevier.com/books/computer-organization-and-design/hennessy/978-0-12-820109-1 | The undergraduate prerequisite to H&P. It is the textbook Penn CIS 5710 uses, and it is gentler than CA:AQA for the pipeline/cache units. | **No** (Penn reports free library access for its own students only). |
| **Herlihy, Shavit, Luchangco, Spear, *The Art of Multiprocessor Programming*, 2e** (Morgan Kaufmann, 2020) **[details not re-verified]** | The theory of lock-free and wait-free structures, linearizability and memory consistency, for Units 11-12. | **No**. |
| *Bonus reading:* Ulrich Drepper, *What Every Programmer Should Know About Memory* (2007), https://www.akkadia.org/drepper/cpumemory.pdf **[URL not re-fetched]**. Also Paul McKenney, *Is Parallel Programming Hard…?* (perfbook), https://mirrors.edge.kernel.org/pub/linux/kernel/people/paulmck/perfbook/perfbook.html **[URL not re-fetched]** | DRAM/cache/NUMA depth (Unit 6) and memory barriers (Unit 11). | **Yes**, both. |

Also considered: Brendan Gregg, *Systems Performance* 2e (Pearson 2020, ISBN 9780136820154), useful for OS-level observability (not free). Joe Duffy, *Concurrent Programming on Windows* (2008), the deepest treatment of the CLR memory model (dated; **[not verified]**).

---

## 6. Open items / caveats
- Harvard CS 61 dated schedule: HTTP 401. Penn CIS 5710 schedule: on Canvas. MIT 6.1910 schedule: behind a login. These are unverifiable.
- The CMU 15-213 year is inferred from the weekday/date pattern (the page says only "Fall").
- Watson 2e chapters 1-4 and 6-10, Albahari ch 13/22/23/25, Alls numbering, and Kokosa 2e ch 12's exact title should be checked against the PDFs. The books were not found on disk by filename search, so if they are stored under other names, check the TOCs from the files.
- Kusswurm 2e: the user said 2019, Apress lists 2018. Chapter numbers above are for the 2nd edition; the 3rd edition (2023) renumbers the chapters.
- Lab targets are hardware-dependent rules of thumb. State the CPU and adjust the target if a measured physical bound (for example, from Fog's tables) says otherwise.
