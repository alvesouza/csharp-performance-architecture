# Course programme - Writing Efficient C#/.NET by Leveraging Computer Architecture

> Tier-2 file, loaded on demand. Source: syllabus research of 2026-12-11
> (`.agent/notes/syllabus-research.md`, verbatim copy). Chapter numbers below were confirmed
> from the publisher TOCs listed in that file or from the PDFs/EPUB in `Livros/` on 2026-12-11
> (Watson 2e, Alls, Albahari, Kokosa 2e, Fabian, Richter, Hejlsberg, Wagner, Fog manuals).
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
(section numbers of the versions in `Livros/`: OC 2021-08-11, OA 2023-06-22, MA 2023-05-26);
**Fab** = Fabian *Data-Oriented Design*; **Kok** = Kokosa, Nasarre, Gosse 2e; **Wat** = Watson 2e;
**Rich** = Richter 4e; **Alls**; **Alb** = Albahari *C# 5.0 in a Nutshell*; **Wag** = Wagner
*More Effective C#* 2e (items); **Hejl** = Hejlsberg et al. 4e; **BOTR** = Book of the Runtime.

| Unit | Title | Primary | Supporting | Model-course lecture |
|---|---|---|---|---|
| 01 | Measurement and the performance model | CS:APP 1.9, 5.2; Wat ch 1 | H&P ch 1; Alls ch 5; Kok ch 3; Fog OC §16, OA §18; BenchmarkDotNet docs | MIT L1, L10; CMU L15 (part) |
| 02 | Data representation and bit-level tricks | CS:APP 2.1-2.4 | Stall ch 9; Rich ch 5, 15; Hejl ch 4 | CMU L2; CU wk 1-2; MIT L3; H61 data representation |
| 03 | Machine code, calling conventions and the JIT | CS:APP 3.1-3.8; Wat ch 3 | Kuss ch 1-3; Fog OA §4, OC §8; Rich ch 1; BOTR `clr-abi.md`; Toub .NET 10/11 (JIT) | CMU L3-6; CU wk 5-8; MIT L4-5, L9; H61 assembly + BinaryBomb |
| 04 | Pipelines, ILP and the code-optimization playbook | CS:APP 4.4, 5.1-5.12 | H&P ch 3, App. C; Stall ch 12, 14; Fog MA §2 + your core's chapter, OC §11; Fog instruction_tables (not on disk) | CMU L15; MIT L2 |
| 05 | Branch prediction and control flow | CS:APP 3.6, 5.11; Fog MA §3 | H&P ch 3; Stall ch 14; Wat ch 5; Rich ch 20 | CMU L3-4; CU wk 6 |
| 06 | The memory hierarchy and cache-friendly code | CS:APP 6.1-6.6 | H&P ch 2, App. B; Stall ch 4-5; Fog OC §9, OA §11; Drepper (gap) | CMU L9-10 + cachelab; CU wk 9-10; MIT L14-15 |
| 07 | Data-oriented layout and value types | Fab ch 1, 4, 8, 9; Kok ch 4, 13 | Rich ch 5; Wag items 3-5; Hejl ch 11; Alls ch 3; CS:APP 3.9; Wat ch 5; Fab ch 15 | (no lecture; CS:APP 3.9 alignment) |
| 08 | Virtual memory, allocators and allocation-free C# | CS:APP 9.1-9.10; Kok ch 2, 5, 6, 14 | MOS ch 3; Wat ch 2; Alls ch 4; Alb ch 12 | CMU L11-14 + malloclab; CU wk 3, 12; MIT L11-12; H61 Malloc |
| 09 | Garbage collector internals and tuning | Kok ch 7-12, 15 | Rich ch 21; Wat ch 2; Alb ch 12; MS Learn GC docs; Maoni *mem-doc*; BOTR `garbage-collection.md` | CMU L14 (CS:APP 9.10) |
| 10 | SIMD, hardware intrinsics and unsafe code | H&P ch 4; Kuss ch 4, 8, 12, 15 | Fog OC §12-13, OA §13; MS Learn SIMD; vectorization guidelines; BOTR `vectors-and-intrinsics.md`; Hejl ch 18; Wat ch 6 (SIMD) | MIT L1; CU wk 15 |
| 11 | Multicore, coherence and the .NET memory model | CS:APP 12.3-12.7; H&P ch 5 | Stall ch 17-18; MOS ch 2, 8; Rich ch 26-27, 29-30; Alb ch 14, 22-23; Wag items 35-42; Alls ch 14-15; Wat ch 4; Fab ch 10; Fog OC §10; BOTR `threading.md` | CMU L21-24; CU wk 13-14; MIT L6-8; H61 synchronization |
| 12 | Lock-free synchronization and concurrent data structures | CS:APP 12.5, 12.7; Rich ch 29 | Rich ch 30; Alb ch 22; Herlihy & Shavit (gap); Toub .NET 10/11 (threading) | MIT L16-17; CU A11 Concurrent Hash Table; CMU L23 |
| 13 | The OS, I/O and async | CS:APP ch 8, 10; Rich ch 28 | MOS ch 2, 5, 11; Stall ch 7-8; Wat ch 4; Wag items 27-34; Alls ch 8-9, 16; Alb ch 14-16 | CMU L16-20; CU wk 10-11; H61 WeensyOS, Shell |
| 14 | Whole-program performance: linking, startup, AOT and profiling (capstone) | CS:APP ch 7, 5.14; Wat ch 3, 8 | Rich ch 1-2; MS Learn Native AOT, dotnet-trace; BOTR `readytorun-overview.md`; Toub .NET 10/11; Bakhvalov (gap) | CMU L7; MIT L19-22 |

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
- Fog, A. *Optimization manuals* (free, <https://www.agner.org/optimize/>). Newer versions exist
  online (optimizing_cpp 2026-09-10, microarchitecture 2026-05-23); section numbers here are for
  the on-disk versions. `instruction_tables.pdf` is not on disk.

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

| Book | What it fills | Free? | URL |
|---|---|---|---|
| Akinshin, *Pro .NET Benchmarking* (Apress, 2019, ISBN 978-1-4842-4940-6) | Statistics and methodology of .NET benchmarking, by the BenchmarkDotNet maintainer (unit 01, every lab) | No (maybe via an institutional Springer/O'Reilly subscription) | <https://link.springer.com/978-1-4842-4940-6> |
| Bakhvalov, *Performance Analysis and Tuning on Modern CPUs*, 2e (Nov 2024) | PMU counters, Top-Down Microarchitecture Analysis, front-end/back-end bottlenecks (units 04-06, 14) | Yes (PDF posted on GitHub, Dec 2024, per the author's blog) | <https://github.com/dendibakh/perf-book> |
| Patterson & Hennessy, *Computer Organization and Design* (RISC-V 2e, 2020 / ARM ed.) | Gentler pipeline/cache treatment than CA:AQA (units 04-06) | No | <https://shop.elsevier.com/books/computer-organization-and-design/hennessy/978-0-12-820109-1> |
| Herlihy, Shavit, Luchangco, Spear, *The Art of Multiprocessor Programming*, 2e (2020) **[details not re-verified]** | Lock-free/wait-free theory, linearizability, memory consistency (units 11-12) | No | (publisher page not verified) |
| Drepper, *What Every Programmer Should Know About Memory* (2007) **[URL not re-fetched]** | DRAM, caches, NUMA in depth (unit 06) | Yes | <https://www.akkadia.org/drepper/cpumemory.pdf> |
| McKenney, *Is Parallel Programming Hard, And, If So, What Can You Do About It?* **[URL not re-fetched]** | Memory barriers, RCU, scalability (unit 11) | Yes | <https://mirrors.edge.kernel.org/pub/linux/kernel/people/paulmck/perfbook/perfbook.html> |
| Fog, *Instruction tables* (2025-09-20 version) | Latency/throughput per instruction and core, needed for the unit 04 bound | Yes | <https://www.agner.org/optimize/> |
| Gregg, *Systems Performance*, 2e (Pearson 2020, ISBN 9780136820154) | OS-level observability (units 13-14) | No | - |
| Duffy, *Concurrent Programming on Windows* (2008) **[not verified]** | Deepest treatment of the CLR memory model (dated) | No | - |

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
