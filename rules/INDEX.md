# Rule index

Grep this file to find the right pack. **Do not read packs to find a rule** — that is
the expensive path this index exists to avoid.

Packs are self-contained: every rule states its own mechanism and carries no citation,
so nothing here depends on an external library. Optional provenance for a curious
reader lives in `docs/09-bibliography.md` and is never required to apply a rule.

## Contract

| Pack | Covers | Skill |
|---|---|---|
| `core.md` | Tier 0: context budget, plan/verify, gates, scope | — |

## Engineering

| Pack | Covers | Skill |
|---|---|---|
| `context.md` | Retrieval ladder, graph/symbol tooling, cache hygiene | `/ctx` |
| `model-routing.md` | Model + effort selection, delegation over switching | `/route` |
| `codebase-work.md` | Reuse, refactor scope, minimal diff, doc comments, conventions | `/codebase` |
| `memory-management.md` | Allocators, GC, pooling, layout, leaks | `/plan-guard` |
| `computer-architecture.md` | Cache, branches, SIMD, NUMA, Amdahl | `/plan-guard` |
| `performance.md` | Measure-first, allocation, batching, async | `/plan-guard` |
| `testing.md` | Test shape, determinism, property tests, fixtures | — |
| `concurrency.md` | Routines, structured concurrency, bounding, cancellation | `/plan-guard` |

## Languages

| Pack | Covers | Skill |
|---|---|---|
| `lang-csharp.md` | C# / .NET | `/langpack` |

## Domain

| Pack | Covers | Skill |
|---|---|---|

## Course content

Course rule files (tier-2, loaded on demand; not governance packs).

| File | Covers |
|---|---|
| `00_estilo_avaliacao.md` | Assessment style - exercise lists, mock exams and grading |
| `01_measurement.md` | Unit 01 - Measurement and the performance model |
| `02_data-representation.md` | Unit 02 - Data representation and bit-level tricks |
| `03_machine-code-jit.md` | Unit 03 - Machine code, calling conventions and the JIT |
| `04_pipelines-ilp.md` | Unit 04 - Pipelines, ILP and the code-optimization playbook |
| `05_branch-prediction.md` | Unit 05 - Branch prediction and control flow |
| `06_memory-hierarchy.md` | Unit 06 - The memory hierarchy and cache-friendly code |
| `07_data-oriented-layout.md` | Unit 07 - Data-oriented layout and value types |
| `08_virtual-memory-allocation.md` | Unit 08 - Virtual memory, allocators and allocation-free C# |
| `09_gc-internals.md` | Unit 09 - Garbage collector internals and tuning |
| `10_simd-intrinsics.md` | Unit 10 - SIMD, hardware intrinsics and unsafe code |
| `11_multicore-memory-model.md` | Unit 11 - Multicore, coherence and the .NET memory model |
| `12_lock-free.md` | Unit 12 - Lock-free synchronization and concurrent data structures |
| `13_os-io-async.md` | Unit 13 - The OS, I/O and async |
| `14_aot-profiling-capstone.md` | Unit 14 - Whole-program performance: linking, startup, AOT and profiling (capstone) |
| `99_course_program.md` | Course programme - Writing Efficient C#/.NET by Leveraging Computer Architecture |

## Rule citation

Rules are cited `<pack-id>#<number>` — e.g. `outbox-cdc#1`, `quant-ml#3`. Use the
citation in review comments, commit messages, and code comments where a non-obvious
constraint needs a reference.

## Editing

Use `/rulesmith`. One pack per change. `python tools/sync_rules.py` after every edit.
Never edit `CLAUDE.md`, `AGENTS.md`, or `.github/**` by hand — they are generated.
