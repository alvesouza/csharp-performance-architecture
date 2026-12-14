# Course programme - Writing Efficient C#/.NET by Leveraging Computer Architecture

**Foundational classes** (deep narration, `/speechify` Step 4b): 01, 02, 03.

> Tier-2 file, loaded on demand. Source: syllabus research of 2026-12-11
> (`.agent/notes/syllabus-research.md`, verbatim copy). Chapter numbers below were confirmed
> from the publisher TOCs listed in that file or from the PDFs/EPUB in `Livros/` on 2026-12-11
> (Watson 2e, Alls, Albahari, Kokosa 2e, Fabian, Richter, Hejlsberg, Wagner, Fog manuals). Books that
> arrived on 2026-12-12 (Akinshin, Bakhvalov 2e, Drepper, Duffy, Herlihy et al. 2e, Gregg 2e, the newer Fog
> manuals incl. `instruction_tables.pdf` and `calling_conventions.pdf`): chapters confirmed from their own
> TOCs (PDF outline/contents pages, EPUB `toc.ncx`) on 2026-12-12; Fog OC sections renumbered accordingly.
> Course page: `Aula/COURSE.md`. Plan: `Map/class-plan.md`. Books on disk: `Livros/BOOKS.md`.

## Identity

Self-study course, 14 units, one lab per unit. Each unit pairs one **architecture concept**
(pipelines, caches, virtual memory, coherence, SIMD, the OS) with the **C#/.NET technique** that
exploits it, and proves the link with a BenchmarkDotNet measurement. Code: C# on **.NET 10 LTS**
(.NET 11 STS for the newest JIT work: deabstraction, runtime async). Prerequisites: fluent C#,
basic data structures; no prior assembly needed.

## Model courses

| Key | Course | Term | Instructors | URL | Role |
|---|---|---|---|---|---|
| **CMU** | 15-213/15-513 Introduction to Computer Systems | Fall 2025 (year inferred from the date pattern) | Phillip Gibbons, Seth Goldstein | <https://www.cs.cmu.edu/~213/schedule.html> | Primary sequence; lecture-by-lecture CS:APP 3e readings; only verified lecture on Code Optimization (L15) |
| **CU** | Cornell CS 3410 Computer System Organization and Programming | Fall 2025 | Giulia Guidi, Kevin Laeufer | <https://www.cs.cornell.edu/courses/cs3410/2025fa/> | Ivy League anchor (architecture side); Cache Simulator and Concurrent Hash Table assignments |
| **MIT** | 6.172 Performance Engineering of Software Systems | Fall 2018 (OCW) | Charles Leiserson, Julian Shun | <https://ocw.mit.edu/courses/6-172-performance-engineering-of-software-systems-fall-2018/> | Performance-engineering layer: Bentley rules, bit hacks, measurement, allocators, cache-oblivious, lock-free |
| **H61** | Harvard CS 61 Systems Programming and Machine Organization | 2026 | Eddie Kohler | <https://cs61.seas.harvard.edu/> | Problem sets only (schedule page returned HTTP 401: unverifiable) |

No university course on .NET performance exists; the .NET layer comes from Microsoft
documentation, the Book of the Runtime, Stephen Toub's yearly posts and the books below.

## Unit x bibliography

Abbreviations: **CS:APP** = Bryant & O'Hallaron 3e (sections verified from the publisher TOC);
**H&P** = Hennessy & Patterson 6e; **Stall** = Stallings 8e; **MOS** = Tanenbaum & Bos 4e;
**Kuss** = Kusswurm 2e; **Fog OC / OA / MA** = Agner Fog, *Optimizing software in C++* /
*Optimizing subroutines in assembly language* / *The microarchitecture of Intel, AMD and VIA CPUs*
(section numbers of the versions in `Livros/`: OC 2026-09-10, OA 2025-12-18, MA 2026-05-23; the OC update
inserted §8 Error handling and exceptions, so every older OC section from §8 on moved up by one);
**Fog IT / CC** = Fog *Instruction tables* (2025-09-20) / *Calling conventions* (2023);
**Akin** = Akinshin *Pro .NET Benchmarking*; **Bakh** = Bakhvalov *Performance Analysis and Tuning on Modern
CPUs* 2e; **Drep** = Drepper *What Every Programmer Should Know About Memory* (§ = section);
**Duffy** = Duffy *Concurrent Programming on Windows*; **AMP** = Herlihy, Shavit, Luchangco, Spear *The Art
of Multiprocessor Programming* 2e; **Gregg** = Gregg *Systems Performance* 2e; **McK** = McKenney *perfbook* (v2025.12.18a);
**Fab** = Fabian *Data-Oriented Design*; **Kok** = Kokosa, Nasarre, Gosse 2e; **Wat** = Watson 2e;
**Rich** = Richter 4e; **Alls**; **Alb** = Albahari *C# 5.0 in a Nutshell*; **Wag** = Wagner
*More Effective C#* 2e (items); **Hejl** = Hejlsberg et al. 4e; **BOTR** = Book of the Runtime.

| Unit | Title | Primary | Supporting | Model-course lecture |
|---|---|---|---|---|
| 01 | Measurement and the performance model | CS:APP 1.9, 5.2; Wat ch 1 | Akin ch 1-4, 9; Bakh ch 2; Gregg ch 2, 12; H&P ch 1; Alls ch 5; Kok ch 3; Fog OC §17, OA §18; BenchmarkDotNet docs | MIT L1, L10; CMU L15 (part) |
| 02 | Data representation and bit-level tricks | CS:APP 2.1-2.4 | Stall ch 9; Rich ch 5, 15; Hejl ch 4; Akin ch 7 (Arithmetic) | CMU L2; CU wk 1-2; MIT L3; H61 data representation |
| 03 | Machine code, calling conventions and the JIT | CS:APP 3.1-3.8; Wat ch 3 | Kuss ch 1-3; Fog OA §4, OC §9, CC §6-7; Akin ch 3 (Compilation), ch 7; Rich ch 1; BOTR `clr-abi.md`; Toub .NET 10/11 (JIT) | CMU L3-6; CU wk 5-8; MIT L4-5, L9; H61 assembly + BinaryBomb |
| 04 | Pipelines, ILP and the code-optimization playbook | CS:APP 4.4, 5.1-5.12 | H&P ch 3, App. C; Stall ch 12, 14; Fog MA §2 + your core's chapter, OC §12, Fog IT; Bakh ch 3, 9 (§9.1); Akin ch 7 (ILP) | CMU L15; MIT L2 |
| 05 | Branch prediction and control flow | CS:APP 3.6, 5.11; Fog MA §3 | H&P ch 3; Stall ch 14; Wat ch 5; Rich ch 20; Bakh ch 10; Akin ch 7 (Branch Prediction) | CMU L3-4; CU wk 6 |
| 06 | The memory hierarchy and cache-friendly code | CS:APP 6.1-6.6 | H&P ch 2, App. B; Stall ch 4-5; Fog OC §10, OA §11; Drep §2-3, §6; Bakh ch 3 (§3.6), ch 8; Akin ch 8 | CMU L9-10 + cachelab; CU wk 9-10; MIT L14-15 |
| 07 | Data-oriented layout and value types | Fab ch 1, 4, 8, 9; Kok ch 4, 13 | Rich ch 5; Wag items 3-5; Hejl ch 11; Alls ch 3; CS:APP 3.9; Wat ch 5; Fab ch 15; Bakh §8.1; Akin ch 8 (Memory Layout) | (no lecture; CS:APP 3.9 alignment) |
| 08 | Virtual memory, allocators and allocation-free C# | CS:APP 9.1-9.10; Kok ch 2, 5, 6, 14 | MOS ch 3; Wat ch 2; Alls ch 4; Alb ch 12; Drep §4; Gregg ch 7; Bakh §3.7, §8.2, §8.4 | CMU L11-14 + malloclab; CU wk 3, 12; MIT L11-12; H61 Malloc |
| 09 | Garbage collector internals and tuning | Kok ch 7-12, 15 | Rich ch 21; Wat ch 2; Alb ch 12; Akin ch 8 (Garbage Collector); MS Learn GC docs; Maoni *mem-doc*; BOTR `garbage-collection.md` | CMU L14 (CS:APP 9.10) |
| 10 | SIMD, hardware intrinsics and unsafe code | H&P ch 4; Kuss ch 4, 8, 12, 15 | Fog OC §13-14, OA §13; Bakh §9.4-9.5; Akin ch 7 (Intrinsics); MS Learn SIMD; vectorization guidelines; BOTR `vectors-and-intrinsics.md`; Hejl ch 18; Wat ch 6 (SIMD) | MIT L1; CU wk 15 |
| 11 | Multicore, coherence and the .NET memory model | CS:APP 12.3-12.7; H&P ch 5 | Stall ch 17-18; MOS ch 2, 8; Rich ch 26-27, 29-30; Alb ch 14, 22-23; Wag items 35-42; Alls ch 14-15; Wat ch 4; Fab ch 10; Fog OC §11; Duffy ch 2, 10; AMP ch 3, App. B; Drep §6.4; Bakh ch 13; McK ch 3, 5, 15, App. C; BOTR `threading.md` | CMU L21-24; CU wk 13-14; MIT L6-8; H61 synchronization |
| 12 | Lock-free synchronization and concurrent data structures | CS:APP 12.5, 12.7; Rich ch 29 | Rich ch 30; Alb ch 22; AMP ch 2-3, 5, 7, 10-11, 13; Duffy ch 10-12; McK ch 9, 14; Toub .NET 10/11 (threading) | MIT L16-17; CU A11 Concurrent Hash Table; CMU L23 |
| 13 | The OS, I/O and async | CS:APP ch 8, 10; Rich ch 28 | MOS ch 2, 5, 11; Stall ch 7-8; Wat ch 4; Wag items 27-34; Alls ch 8-9, 16; Alb ch 14-16; Duffy ch 7-8, 15; Gregg ch 3, 8-10 | CMU L16-20; CU wk 10-11; H61 WeensyOS, Shell |
| 14 | Whole-program performance: linking, startup, AOT and profiling (capstone) | CS:APP ch 7, 5.14; Wat ch 3, 8 | Rich ch 1-2; MS Learn Native AOT, dotnet-trace; BOTR `readytorun-overview.md`; Toub .NET 10/11; Bakh ch 4-7, 11; Gregg ch 6, 13; Akin ch 5-6 | CMU L7; MIT L19-22 |

## Bibliography

**Primary**
- Bryant, R. E.; O'Hallaron, D. R. *Computer Systems: A Programmer's Perspective*, 3rd ed.
  Pearson, 2015. Backbone of units 01-06, 08, 11-14. The 2nd ed. (2010, IA32-first) is also on
  disk as a backup, cited at chapter level only.
- Kokosa, K.; Nasarre, C.; Gosse, K. *Pro .NET Memory Management*, 2nd ed. Apress, 2024.
  Units 07-09. Ch 12 is "Object Lifetime" (confirmed from the PDF TOC).
- Watson, B. *Writing High-Performance .NET Code*, 2nd ed. 2018. Chapters confirmed from the
  PDF TOC and its own cross-references: 1 Performance Measurement and Tools; 2 Memory
  Management; 3 JIT Compilation; 4 Asynchronous Programming; 5 General Coding and Class Design;
  6 Using the .NET Framework (has the SIMD section); 7 Performance Counters; 8 ETW Events;
  9 Code Safety and Analysis; 10 Building a Performance-Minded Team. Written for .NET Framework
  4.7 / .NET Core 2: tools (NGEN, performance counters) are dated, principles are not.

**Complementary**
- Hennessy, J. L.; Patterson, D. A. *Computer Architecture: A Quantitative Approach*, 6th ed.
  Morgan Kaufmann, 2017 (+ solutions manual on disk). Units 04-06, 10-11.
- Stallings, W. *Computer Organization and Architecture*, 8th ed. Prentice Hall, 2010.
- Tanenbaum, A. S.; Bos, H. *Modern Operating Systems*, 4th ed. Pearson, 2014. Units 08, 11, 13.
- Kusswurm, D. *Modern X86 Assembly Language Programming*, 2nd ed. Apress, **2018** (copyright
  page; the file name says 2019). Chapter numbers are for the 2nd ed.; the 3rd ed. (2023)
  renumbers them.
- Fabian, R. *Data-Oriented Design*. 2018 (free online). Chapters confirmed from the PDF:
  1 Data-Oriented Design; 4 Component Based Objects; 8 Optimisations; 9 Helping the compiler;
  10 Concurrency; 15 Hardware.
- Richter, J. *CLR via C#*, 4th ed. Microsoft Press, 2012 (pre-press PDF).
- Alls, J. *High-Performance Programming in C# and .NET*. Packt, 2022 (C# 10 / .NET 6).
  16 chapters, confirmed from the PDF.
- Fog, A. *Optimization manuals* (free, <https://www.agner.org/optimize/>), all five on disk in
  their current versions: optimizing_cpp 2026-09-10 (sections renumbered from §8 on: §9 compiler
  optimizations, §10 memory access, §11 multithreading, §12 out-of-order execution, §13-14 vector
  code, §17 testing speed), optimizing_assembly 2025-12-18, microarchitecture 2026-05-23 (adds §25
  Zen 5), instruction_tables 2025-09-20 (latency/throughput per core: the unit 04 bound),
  calling_conventions 2023 (§6 register usage, §7 function calling conventions: unit 03).
- Akinshin, A. *Pro .NET Benchmarking: The Art of Performance Measurement*. Apress, 2019 (EPUB, no
  fixed pages; ISBN 978-1-4842-4941-3). By the BenchmarkDotNet maintainer. Chapters: 1 Introducing
  Benchmarking; 2 Common Benchmarking Pitfalls; 3 How Environment Affects Performance; 4 Statistics
  for Performance Engineers; 5 Performance Analysis and Performance Testing; 6 Diagnostic Tools;
  7 CPU-Bound Benchmarks; 8 Memory-Bound Benchmarks; 9 Hardware and Software Timers. Units 01
  (main methodology text), 02-07, 09-11, 14. Its "An Exercise" boxes are mostly open-ended labs on
  old runtimes; the numeric ones are used in list L01.
- Bakhvalov, D. *Performance Analysis and Tuning on Modern CPUs*, 2nd ed. Self-published, 2024
  (free PDF). Chapters: 1 Introduction; 2 Measuring Performance; 3 CPU Microarchitecture;
  4 Terminology and Metrics; 5 Performance Analysis Approaches; 6 CPU Features for Performance
  Analysis (TMA, LBR, PEBS); 7 Overview of Performance Analysis Tools; 8 Optimizing Memory Accesses;
  9 Optimizing Computations; 10 Optimizing Branch Prediction; 11 Machine Code Layout Optimizations;
  12 Other Tuning Areas; 13 Optimizing Multithreaded Applications. Units 01, 04-08, 10-11, 14.
  Each chapter ends with "Questions and Exercises" (used in lists L05, L06, L14).
- Drepper, U. *What Every Programmer Should Know About Memory*. Red Hat, 2007 (free). Sections:
  2 Commodity Hardware Today; 3 CPU Caches; 4 Virtual Memory; 5 NUMA Support; 6 What Programmers
  Can Do; 7 Memory Performance Tools; 8 Upcoming Technology. Units 06, 08, 11. No exercises.
- Duffy, J. *Concurrent Programming on Windows*. Addison-Wesley, 2009 (first printing Oct 2008).
  Chapters: 2 Synchronization and Time; 3 Threads; 5 Windows Kernel Synchronization; 7 Thread
  Pools; 8 Asynchronous Programming Models; 10 Memory Models and Lock Freedom; 11 Concurrency
  Hazards; 12 Parallel Containers; 14 Performance and Scalability; 15 Input and Output. Units 11-13.
  The deepest treatment of the CLR 2.0 memory model; APIs are .NET 3.5/4.0-era. No exercises.
- Herlihy, M.; Shavit, N.; Luchangco, V.; Spear, M. *The Art of Multiprocessor Programming*, 2nd ed.
  Morgan Kaufmann, 2021 (EPUB). Ch 2 Mutual exclusion; 3 Concurrent objects (linearizability,
  §3.7 memory consistency models); 5 Relative power of synchronization operations (consensus,
  compareAndSet); 7 Spin locks and contention; 10 Queues, memory management, and the ABA problem;
  11 Stacks and elimination; 13 Concurrent hashing; App. B Hardware basics. Units 11-12. Every
  chapter ends with exercises.
- Gregg, B. *Systems Performance: Enterprise and the Cloud*, 2nd ed. Addison-Wesley, 2021 (file says
  2020; ISBN 978-0-13-682015-4). Chapters: 2 Methodologies; 3 Operating Systems; 5 Applications;
  6 CPUs; 7 Memory; 8 File Systems; 9 Disks; 10 Network; 12 Benchmarking; 13 perf. Units 01, 08,
  13-14. Linux-centred; every chapter ends with exercises (mostly conceptual or lab tasks).
- McKenney, P. E. (ed.) *Is Parallel Programming Hard, And, If So, What Can You Do About It?* (perfbook),
  release v2025.12.18a (free, CC BY-SA; file `perfbook.2025.12.18a.pdf`, 686 pp; printed page = PDF page
  minus 12). Chapters confirmed from the PDF contents: 3 Hardware and its Habits (§3.2 costs of cache misses,
  atomics, barriers); 5 Counting (§5.2 statistical counters = per-thread accumulation); 9 Deferred Processing
  (§9.2 reference counting, §9.3 hazard pointers, §9.5 RCU); 14 Advanced Synchronization (§14.2
  Non-Blocking Synchronization); 15 Advanced Synchronization: Memory Ordering; App. C Why Memory Barriers?
  (MESI, store buffers, invalidate queues). Units 11-12. Every chapter has Quick Quizzes, answered in App. E.

**Reference**
- Albahari, J.; Albahari, B. *C# 5.0 in a Nutshell*. O'Reilly, 2012 (EPUB). Chapters confirmed
  from the EPUB TOC: 12 Disposal and Garbage Collection; 13 Diagnostics and Code Contracts;
  14 Concurrency & Asynchrony; 15 Streams and I/O; 16 Networking; 22 Advanced Threading;
  23 Parallel Programming; 25 Native and COM Interoperability. Old C# version: use it for
  threading concepts, not for current APIs.
- Wagner, B. *More Effective C#*, 2nd ed. Addison-Wesley, 2017. Items 3-5 (value types), 27-34
  (async), 35-42 (parallel, locks).
- Hejlsberg, A. et al. *The C# Programming Language*, 4th ed. Addison-Wesley, 2010. Ch 4 Types,
  11 Structs, 18 Unsafe Code.
- McMillan, M. *Data Structures and Algorithms in C#*. Cambridge UP, 2007. On disk, not mapped
  to a unit (algorithms background only).
- Web: BenchmarkDotNet docs <https://benchmarkdotnet.org/articles/overview.html>; Toub,
  *Performance Improvements in .NET 10* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/>
  and *in .NET 11* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/>;
  BOTR <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>; MS Learn SIMD
  <https://learn.microsoft.com/en-us/dotnet/standard/simd>; vectorization guidelines
  <https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/vectorization-guidelines.md>;
  GC fundamentals <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals>;
  GC config <https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector>;
  Maoni Stephens *mem-doc* <https://github.com/Maoni0/mem-doc>; dotnet-trace
  <https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-trace>; PerfView
  <https://github.com/microsoft/perfview>; Native AOT
  <https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/>.

## Missing books that would improve the course

Still missing after the 2026-12-12 arrivals (Akinshin, Bakhvalov 2e, Drepper, Duffy, Herlihy et al. 2e,
Gregg 2e and Fog's *Instruction tables* moved to the bibliography above) and McKenney's *perfbook* (on disk
since 2026-12-14, moved to the bibliography).

| Book | What it fills | Free? | URL |
|---|---|---|---|
| Patterson & Hennessy, *Computer Organization and Design* (RISC-V 2e, 2020 / ARM ed.) | Gentler pipeline/cache treatment than CA:AQA (units 04-06) | No | <https://shop.elsevier.com/books/computer-organization-and-design/hennessy/978-0-12-820109-1> |

## Directory structure

| Dir | Purpose |
|---|---|
| `Aula/` | `COURSE.md`, `_preamble.tex`, one Beamer deck per unit in `class-NN/` |
| `Labs/` | `Labs.sln`, `Bench/` (BenchmarkDotNet project), `lab-NN-<slug>/README.md` statements |
| `Listas/` | exercise lists; `lista-exam.tex` template |
| `Livros/` | books (gitignored) + `BOOKS.md` |
| `Monitoria/`, `Resolucao/` | tutorial material, generated solutions |
| `Simulados/` | quiz MD files for `quiz.html` |
| `Leituras/` | chapter extracts and TTS scripts |
| `Map/` | Obsidian maps: `class-plan.md`, `books-index.md`, `study-guide.md` |
| `NotebookLM/` | prompts (`slides/`, `audio/`, `video/`) and `sources/` (gitignored) |
| `rules/` | `00`, `01`-`14`, `99`: course rules; files without a `NN_` prefix are governance packs |
| `.agent/` | `plans/`, `notes/` (includes `syllabus-research.md`) |

## Rules index

| File | Content |
|---|---|
| `rules/00_estilo_avaliacao.md` | list / mock-exam / grading style for this course |
| `rules/01_measurement.md` | unit 01 |
| `rules/02_data-representation.md` | unit 02 |
| `rules/03_machine-code-jit.md` | unit 03 |
| `rules/04_pipelines-ilp.md` | unit 04 |
| `rules/05_branch-prediction.md` | unit 05 |
| `rules/06_memory-hierarchy.md` | unit 06 |
| `rules/07_data-oriented-layout.md` | unit 07 |
| `rules/08_virtual-memory-allocation.md` | unit 08 |
| `rules/09_gc-internals.md` | unit 09 |
| `rules/10_simd-intrinsics.md` | unit 10 |
| `rules/11_multicore-memory-model.md` | unit 11 |
| `rules/12_lock-free.md` | unit 12 |
| `rules/13_os-io-async.md` | unit 13 |
| `rules/14_aot-profiling-capstone.md` | unit 14 |
| `rules/99_course_program.md` | this file |
