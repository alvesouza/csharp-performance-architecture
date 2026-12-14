# Book TOCs confirmed from `Livros/` (2026-12-11)

Read with `pdftotext` (unicode file names were copied to ASCII names first: poppler on Windows
cannot open names containing U+2019) and the EPUB's `toc.ncx`.

- **Watson 2e** (Smashwords PDF, 470 pp., no printed page numbers): 1 Performance Measurement and Tools;
  2 Memory Management; 3 JIT Compilation; 4 Asynchronous Programming; 5 General Coding and Class Design;
  6 Using the .NET Framework (includes SIMD); 7 Performance Counters; 8 ETW Events; 9 Code Safety and
  Analysis; 10 Building a Performance-Minded Team; appendices Kick-Start, Big O. Numbering confirmed by
  the book's own cross-references ("See Chapter 2 for ... garbage collection", "Chapter 8 ... ETW").
- **Alls (Packt 2022)**: 16 chapters, as in the syllabus file (1 Introducing C# 10.0 and .NET 6 ...
  16 Asynchronous Programming).
- **Albahari C# 5.0 in a Nutshell (EPUB)**: 12 Disposal and GC; 13 Diagnostics and Code Contracts;
  14 Concurrency & Asynchrony; 15 Streams and I/O; 16 Networking; 22 Advanced Threading;
  23 Parallel Programming; 25 Native and COM Interoperability.
- **Kokosa 2e** (printed start page): 1 Basic Concepts 1; 2 Low-Level Memory Management 37;
  3 Memory Measurements 77; 4 .NET Fundamentals 131; 5 Memory Partitioning 207; 6 Memory Allocation 267;
  7 GC Introduction 343; 8 Mark Phase 399; 9 Plan Phase 437; 10 Sweep and Compact 465;
  11 GC Flavors and Settings 485; 12 Object Lifetime 529; 13 Miscellaneous Topics 581;
  14 Advanced Techniques 653; 15 Programmatical APIs 699.
- **Fabian 2018** (printed start page): 1 Data-Oriented Design 1; 2 Relational Databases 27;
  3 Existential Processing 59; 4 Component Based Objects 87; 5 Hierarchical Level of Detail 103;
  6 Searching 121; 7 Sorting 133; 8 Optimisations 143; 9 Helping the compiler 175; 10 Concurrency 193;
  11 Finite State Machines 205; 12 In Practice 221; 13 Maintenance and reuse 235; 14 What's wrong? 247;
  15 Hardware 277; 16 Sourcecode 289. (The syllabus' web-based numbering stopped at 11; the PDF has 16.)
- **Richter 4e**: ch 2 = Building, Packaging, Deploying, and Administering Applications and Types;
  15 Enumerated Types and Bit Flags; 16 Arrays; 20 Exceptions and State Management; rest as syllabus.
- **Hejlsberg 4e** (printed start page): 4 Types 139; 10 Classes 467; 11 Structs 607; 12 Arrays 625;
  18 Unsafe Code 709.
- **Wagner 2e**: items 3-5 value types, 27-34 async, 35-42 parallel/locks (titles match the syllabus).
- **Kusswurm 2e**: copyright 2018 (file name says 2019), ISBN 978-1-4842-4062-5.
- **Fog manuals on disk**: optimizing_cpp 2021-08-11 (§8 compiler opts, §9 memory access, §10 multithreading,
  §11 out-of-order, §12 vector ops, §13 multiple instruction-set versions, §16 testing speed);
  optimizing_assembly 2023-06-22 (§4 ABI standards, §11 memory access, §12 loops, §13 vector programming,
  §18 measuring performance); microarchitecture 2023-05-26 (§2 out-of-order, §3 branch prediction,
  §11 Skylake, §12 Ice/Tiger Lake, §13 Alder Lake, §22 Zen 1-2, §23 Zen 3, §24 Zen 4).
  (Superseded on 2026-12-12, see below.)

## Arrivals of 2026-12-12 (TOCs read from the files)

- **Fog manuals replaced**: optimizing_cpp 2026-09-10 (182 pp.): new §8 Error handling and exceptions, so
  §9 compiler optimizations, §10 memory access, §11 multithreading, §12 out-of-order, §13 vector operations,
  §14 multiple instruction-set versions, §17 testing speed. optimizing_assembly 2025-12-18 (156 pp.): §4, §11,
  §12, §13, §18 unchanged. microarchitecture 2026-05-23 (278 pp.): §2, §3, §11-13, §22-24 unchanged, new §25
  Zen 5. instruction_tables 2025-09-20 (485 pp.). calling_conventions last updated 2023-02-01 (60 pp.):
  §6 Register usage, §7 Function calling conventions, §8 Name mangling, §13 Memory models.
- **Akinshin 2019** (EPUB `toc.ncx`): 1 Introducing Benchmarking; 2 Common Benchmarking Pitfalls; 3 How
  Environment Affects Performance; 4 Statistics for Performance Engineers; 5 Performance Analysis and
  Performance Testing; 6 Diagnostic Tools; 7 CPU-Bound Benchmarks; 8 Memory-Bound Benchmarks; 9 Hardware and
  Software Timers. "An Exercise" boxes in ch 3 and 9 (mostly labs on legacy runtimes); inline exercises in
  ch 2 (cold start), ch 4 (percentiles; "Lie with Small Samples" -> list L01 Q6).
- **Bakhvalov 2e 2024** (340 pp., printed = PDF page): 1 Introduction 11; 2 Measuring Performance 23; 3 CPU
  Microarchitecture 38; 4 Terminology and Metrics 77; 5 Performance Analysis Approaches 98; 6 CPU Features for
  Performance Analysis 129; 7 Overview of Performance Analysis Tools 159; 8 Optimizing Memory Accesses 193;
  9 Optimizing Computations 210; 10 Optimizing Branch Prediction 236; 11 Machine Code Layout Optimizations 244;
  12 Other Tuning Areas 261; 13 Optimizing Multithreaded Applications 286. "Questions and Exercises" at the end
  of ch 2-13 (used: ch 3 Q3/4/7/8 -> L06 Q6; ch 6 Q1-3 -> L14 Q8; ch 10 Q1 -> L05 Q8).
- **Drepper 2007** (114 pp.): 1 Introduction; 2 Commodity Hardware Today; 3 CPU Caches; 4 Virtual Memory;
  5 NUMA Support; 6 What Programmers Can Do (6.1 Bypassing the Cache ... 6.4 Multi-Thread Optimizations,
  6.5 NUMA Programming); 7 Memory Performance Tools; 8 Upcoming Technology. No exercises.
- **Duffy 2009** (967 pp.): 1 Introduction 3; 2 Synchronization and Time 13; 3 Threads 79; 4 Advanced Threads
  127; 5 Windows Kernel Synchronization 183; 6 Data and Control Synchronization 253; 7 Thread Pools 315;
  8 Asynchronous Programming Models 399; 9 Fibers 429; 10 Memory Models and Lock Freedom 477; 11 Concurrency
  Hazards 545; 12 Parallel Containers 613; 13 Data and Task Parallelism 657; 14 Performance and Scalability 735;
  15 Input and Output 785; 16 Graphical User Interfaces 829. No exercises.
- **Herlihy, Shavit, Luchangco, Spear 2e** (EPUB, copyright 2021): 1 Introduction; 2 Mutual exclusion;
  3 Concurrent objects; 4 Foundations of shared memory; 5 Relative power of primitive synchronization
  operations; 6 Universality of consensus; 7 Spin locks and contention; 8 Monitors and blocking
  synchronization; 9 Linked lists; 10 Queues, memory management, and the ABA problem; 11 Stacks and
  elimination; 12 Counting, sorting, and distributed coordination; 13 Concurrent hashing; 14 Skiplists;
  15 Priority queues; 16 Scheduling and work distribution; 17 Data parallelism; 18 Barriers; 19 Optimism and
  manual memory management; 20 Transactional programming; App. A Software basics; App. B Hardware basics.
  Exercises at every chapter end (x.y "Exercises"); EPUB has page-break markers. Relevant to lists L11/L12.
- **Gregg 2e** (929 pp., copyright 2021): 1 Introduction 1; 2 Methodologies 21; 3 Operating Systems 89;
  4 Observability Tools 129; 5 Applications 171; 6 CPUs 219; 7 Memory 303; 8 File Systems 359; 9 Disks 423;
  10 Network 499; 11 Cloud Computing 579; 12 Benchmarking 641; 13 perf 671; 14 Ftrace 705; 15 BPF 751;
  16 Case Study 783. Exercises at the end of ch 2-12 (terminology/conceptual bullets plus lab tasks).
