---
tags: [map, cross-reference]
date: 2026-12-11
---
# Study Guide

Order and cadence: [[Aula/COURSE]] (one unit per week, capstone two weeks). Overview table and
dependencies: [[Map/class-plan]]. Book chapters by unit: [[Map/books-index]].

## The loop for every unit

1. **Read** the main sections (rule file header), then the deck. `/convert` turns a deck or a
   chapter into Markdown; `/summarize` condenses it; `/speechify rules/NN_<slug>.md` gives a
   narration for a commute.
2. **Rules file**: key concepts, pitfalls, code patterns. Answer the self-check questions
   without looking, then check against the readings.
3. **Predict, then measure** in the lab. A lab is done when the measurable target is met or
   explained by a measured bound (see [[Labs/README]]).
4. **Practise** with real book exercises: `/exercise-plan <topics>` (source line and full
   statement for each exercise), `/solution` for worked solutions. CS:APP practice problems
   have answers at the end of each chapter; the instructor's manual on disk is for the 2e.
5. **Test**: `/quiz-gen` for a quiz, `/quiz-analyze` to track weak spots over time.
6. **Checkpoint** after units 05, 08, 10 and 14: `/exam-gen <block topics>` builds a mock exam
   in the style of `rules/00_estilo_avaliacao.md`; `/exam-grade` grades your answers.

Optional: `/notes class-NN` for dense interlinked notes, `/notebooklm Aula/` for NotebookLM
prompts (set Settings -> Output language = English first), `/explainer <topic>` for a narrated
video (e.g. "false sharing and MESI"), `/companion <model>` for an interactive page (e.g. AMAT
of a two-level cache).

## Unit 01: Measurement and the performance model

### Before the lab
- Read: CS:APP 1.9, 5.2; Watson 2e ch 1 (full list in the header of [[rules/01_measurement]]).
- Deck: [[Aula/class-01/class-01-measurement.pdf|class 01]].
- Rules: [[rules/01_measurement|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-01-measurement/README|Lab 01]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP practice problems of 5.2 (CPE) and 1.9 (Amdahl). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/01_measurement.md`, then `/quiz-analyze` on the results.
- Feeds: every later unit.

## Unit 02: Data representation and bit-level tricks

### Before the lab
- Read: CS:APP 2.1-2.4 (full list in the header of [[rules/02_data-representation]]).
- Deck: [[Aula/class-02/class-02-data-representation.pdf|class 02]].
- Rules: [[rules/02_data-representation|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-02-data-representation/README|Lab 02]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 2 practice problems (two's complement, IEEE 754). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/02_data-representation.md`, then `/quiz-analyze` on the results.
- Feeds: 05 (branch-free masks), 10 (lane masks).

## Unit 03: Machine code, calling conventions and the JIT

### Before the lab
- Read: CS:APP 3.1-3.8; Watson 2e ch 3 (full list in the header of [[rules/03_machine-code-jit]]).
- Deck: [[Aula/class-03/class-03-machine-code-jit.pdf|class 03]].
- Rules: [[rules/03_machine-code-jit|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-03-machine-code-jit/README|Lab 03]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 3 practice problems (reading assembly). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/03_machine-code-jit.md`, then `/quiz-analyze` on the results.
- Feeds: 04, 05, 10, 14.

## Unit 04: Pipelines, ILP and the code-optimization playbook

### Before the lab
- Read: CS:APP 4.4, 5.1-5.12 (full list in the header of [[rules/04_pipelines-ilp]]).
- Deck: [[Aula/class-04/class-04-pipelines-ilp.pdf|class 04]].
- Rules: [[rules/04_pipelines-ilp|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-04-pipelines-ilp/README|Lab 04]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 5 practice and homework problems (CPE bounds, unrolling). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/04_pipelines-ilp.md`, then `/quiz-analyze` on the results.
- Feeds: 05, 10.

## Unit 05: Branch prediction and control flow

### Before the lab
- Read: CS:APP 3.6, 5.11; Fog microarchitecture §3 (full list in the header of [[rules/05_branch-prediction]]).
- Deck: [[Aula/class-05/class-05-branch-prediction.pdf|class 05]].
- Rules: [[rules/05_branch-prediction|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-05-branch-prediction/README|Lab 05]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP 3.6 practice problems (conditional moves). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/05_branch-prediction.md`, then `/quiz-analyze` on the results.
- Feeds: 10.

## Unit 06: The memory hierarchy and cache-friendly code

### Before the lab
- Read: CS:APP 6.1-6.6 (full list in the header of [[rules/06_memory-hierarchy]]).
- Deck: [[Aula/class-06/class-06-memory-hierarchy.pdf|class 06]].
- Rules: [[rules/06_memory-hierarchy|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-06-memory-hierarchy/README|Lab 06]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 6 practice problems (cache organization, miss counts); H&P ch 2 exercises. `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/06_memory-hierarchy.md`, then `/quiz-analyze` on the results.
- Feeds: 07, 10, 11.

## Unit 07: Data-oriented layout and value types

### Before the lab
- Read: Fabian ch 1, 4, 8, 9; Kokosa 2e ch 4, 13 (full list in the header of [[rules/07_data-oriented-layout]]).
- Deck: [[Aula/class-07/class-07-data-oriented-layout.pdf|class 07]].
- Rules: [[rules/07_data-oriented-layout|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-07-data-oriented-layout/README|Lab 07]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP 3.9 practice problems (alignment). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/07_data-oriented-layout.md`, then `/quiz-analyze` on the results.
- Feeds: 08, 10, 14.

## Unit 08: Virtual memory, allocators and allocation-free C#

### Before the lab
- Read: CS:APP 9.1-9.10; Kokosa 2e ch 2, 5, 6, 14 (full list in the header of [[rules/08_virtual-memory-allocation]]).
- Deck: [[Aula/class-08/class-08-virtual-memory-allocation.pdf|class 08]].
- Rules: [[rules/08_virtual-memory-allocation|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-08-virtual-memory-allocation/README|Lab 08]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 9 practice problems (address translation, allocators). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/08_virtual-memory-allocation.md`, then `/quiz-analyze` on the results.
- Feeds: 09, 13, 14.

## Unit 09: Garbage collector internals and tuning

### Before the lab
- Read: Kokosa 2e ch 7-12, 15 (full list in the header of [[rules/09_gc-internals]]).
- Deck: [[Aula/class-09/class-09-gc-internals.pdf|class 09]].
- Rules: [[rules/09_gc-internals|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-09-gc-internals/README|Lab 09]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: H&P/CS:APP have no GC exercises: self-check questions + lab. `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/09_gc-internals.md`, then `/quiz-analyze` on the results.
- Feeds: 14.

## Unit 10: SIMD, hardware intrinsics and unsafe code

### Before the lab
- Read: H&P 6e ch 4; Kusswurm 2e ch 4, 8, 12, 15 (full list in the header of [[rules/10_simd-intrinsics]]).
- Deck: [[Aula/class-10/class-10-simd-intrinsics.pdf|class 10]].
- Rules: [[rules/10_simd-intrinsics|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-10-simd-intrinsics/README|Lab 10]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: H&P ch 4 exercises (check with the solutions manual). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/10_simd-intrinsics.md`, then `/quiz-analyze` on the results.
- Feeds: 14.

## Unit 11: Multicore, coherence and the .NET memory model

### Before the lab
- Read: CS:APP 12.3-12.7; H&P 6e ch 5 (full list in the header of [[rules/11_multicore-memory-model]]).
- Deck: [[Aula/class-11/class-11-multicore-memory-model.pdf|class 11]].
- Rules: [[rules/11_multicore-memory-model|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-11-multicore-memory-model/README|Lab 11]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 12 practice problems; H&P ch 5 exercises (coherence). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/11_multicore-memory-model.md`, then `/quiz-analyze` on the results.
- Feeds: 12, 13.

## Unit 12: Lock-free synchronization and concurrent data structures

### Before the lab
- Read: CS:APP 12.5, 12.7; Richter 4e ch 29 (full list in the header of [[rules/12_lock-free]]).
- Deck: [[Aula/class-12/class-12-lock-free.pdf|class 12]].
- Rules: [[rules/12_lock-free|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-12-lock-free/README|Lab 12]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP 12.5 practice problems (semaphores, races). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/12_lock-free.md`, then `/quiz-analyze` on the results.
- Feeds: 13, 14.

## Unit 13: The OS, I/O and async

### Before the lab
- Read: CS:APP ch 8, 10; Richter 4e ch 28 (full list in the header of [[rules/13_os-io-async]]).
- Deck: [[Aula/class-13/class-13-os-io-async.pdf|class 13]].
- Rules: [[rules/13_os-io-async|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-13-os-io-async/README|Lab 13]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 8 and 10 practice problems. `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/13_os-io-async.md`, then `/quiz-analyze` on the results.
- Feeds: 14.

## Unit 14: Whole-program performance: linking, startup, AOT and profiling (capstone)

### Before the lab
- Read: CS:APP ch 7, 5.14; Watson 2e ch 3, 8 (full list in the header of [[rules/14_aot-profiling-capstone]]).
- Deck: [[Aula/class-14/class-14-aot-profiling-capstone.pdf|class 14]].
- Rules: [[rules/14_aot-profiling-capstone|key concepts and pitfalls]]; answer its self-check questions in writing.

### Lab
- [[Labs/lab-14-aot-profiling-capstone/README|Lab 14]]: write the predicted ratio and the reason first, then measure; `REPORT.md`.

### After
- Practice: CS:APP ch 7 practice problems (symbols, relocation). `/exercise-plan` builds the list with pages.
- Quiz: `/quiz-gen rules/14_aot-profiling-capstone.md`, then `/quiz-analyze` on the results.
- Feeds: -.
