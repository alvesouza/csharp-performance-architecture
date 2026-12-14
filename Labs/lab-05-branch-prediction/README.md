# Lab 05 - Branch prediction and control flow

> **Unit** - `rules/05_branch-prediction.md` · **Deck** - `Aula/class-05/class-05-branch-prediction.pdf`
> **Code** - `Labs/Bench/Lab05/` · **Model** - CMU 15-213 L3-4 (control); Cornell CS 3410 wk 6

## Goal

Measure the cost of a mispredicted branch, then remove the branch so the cost no longer
depends on the data.

## Setup

- `Bench/Lab05/BranchBenchmarks.cs`, `[MemoryDiagnoser]`, `[DisassemblyDiagnoser(maxDepth: 1)]`.
- `byte[]` of 1,048,576 random values (`Random(42)`), and a sorted copy.
- Optional: `[HardwareCounters(HardwareCounter.BranchMispredictions, HardwareCounter.BranchInstructions)]`
  (Windows, elevated shell, `BenchmarkDotNet.Diagnostics.Windows` package) or `perf stat -e
  branch-misses` on Linux.

## Tasks

1. `BranchySorted` (baseline): `if (b >= 128) sum += b;` over the sorted array.
2. `BranchyRandom`: same code, random array.
3. `BranchFree`: compute a mask, e.g. `int m = (127 - b) >> 31; sum += b & m;` (all ones when
   $b \ge 128$). Prove the identity in the report.
4. Check the disassembly of `BranchyRandom`: recent JITs can if-convert simple patterns into
   `cmov`. If yours did, the "branchy" version is already branch-free; make it branchy again
   (e.g. a larger body) and note which JIT version did what.
5. Lookup table vs `switch`: map a byte to one of 8 categories with a `switch` statement and
   with a `ReadOnlySpan<byte>` table (`static ReadOnlySpan<byte> T => [...]`), random input.
6. Exceptions on a hot path: parse 10,000 strings, 10% invalid, with `int.Parse` in
   `try/catch` vs `int.TryParse`. Report the ratio.

## Measurable target

- Misprediction rate measured (counters) or inferred: report mispredictions per element for
  sorted vs random.
- `BranchFree` on random data measured against `BranchySorted` (Ratio column, with its error) and
  explained in `REPORT.md`: how many instructions per element each loop runs (from the disassembly)
  and why a predicted branch can beat the mask. There is no fixed ratio to reach: on the course's
  i7-9750H (deck 05, "Reading the results") `BranchFree` on random data took 2.146 ms against
  1.325 ms for `Branchy` on sorted data, a ratio of 1.62, while it was 0.30 of `Branchy` on random
  data (7.205 ms). Report both ratios on your CPU; a `BranchFree` that stays slower than the
  sorted branchy loop, with a correct explanation, meets the target.
- Hardware dependency: predictor design and misprediction penalty of your core (Fog
  microarchitecture §3 and your core's chapter).

## Deliverable

`REPORT.md` with the table, the counter values or the penalty estimate
$(\,t_\text{random} - t_\text{sorted})/(\text{mispredictions})$, and the disassembly excerpts.

## Readings

CS:APP 3e 3.6, 5.11; Fog microarchitecture §3; H&P 6e ch 3; Stallings 8e ch 14;
Watson 2e ch 5 (exceptions); Richter 4e ch 20.
