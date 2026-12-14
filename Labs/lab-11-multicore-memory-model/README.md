# Lab 11 - Multicore, coherence and the .NET memory model

> **Unit** - `rules/11_multicore-memory-model.md` · **Deck** - `Aula/class-11/class-11-multicore-memory-model.pdf`
> **Code** - `Labs/Bench/Lab11/` · **Model** - CMU 15-213 L21-24; Cornell CS 3410 wk 13-14; MIT 6.172 L6-8

## Goal

See cache coherence as a cost: the same per-thread work slows down when threads write to the
same cache line, and scales when they do not.

## Setup

- `Bench/Lab11/CounterBenchmarks.cs`. $T$ threads each perform $M$ increments (e.g.
  $M = 10^7$). `[Params]` for $T$: 1, 2, 4, ..., up to your physical core count.
- Start the threads together (a `Barrier` or `ManualResetEventSlim`), join them, return the
  total; check it equals $T \cdot M$.
- `[DisassemblyDiagnoser]` to confirm the loops really store to memory each iteration.

## Tasks

1. `SharedInterlocked`: every thread does `Interlocked.Increment(ref shared)`.
2. `AdjacentSlots` (false sharing): `long[] slots`, thread $t$ increments `slots[t]`.
3. `PaddedSlots`: one slot per 128 bytes, as `PaddedLong`
   (`[StructLayout(LayoutKind.Explicit, Size = 128)]`, value at `[FieldOffset(64)]`, see
   `rules/11`), or index `t * 16 + 8` in a `long[]`. 128 rather than 64 because adjacent-line
   prefetchers pair lines on many Intel cores; offset 64 (or the `+ 8`) because otherwise slot 0
   shares a line with the array's header, whose length the bounds check reads every iteration.
4. `LocalThenMerge`: count in a local, write once at the end.
5. Mark `LocalThenMerge` as the baseline (BenchmarkDotNet computes the Ratio within each $T$).
   Because the per-thread work $M$ is fixed, ideal scaling keeps the time constant, so the
   parallel efficiency is $E(T) = t_1 / t_T$ for each method, computed from the Mean column.
6. Memory-model experiment (console): the store-buffer litmus test (two threads, `x = 1; r1 = y;`
   and `y = 1; r2 = x;`), $10^6$ trials, count outcomes with $r1 = r2 = 0$. Repeat with
   `Interlocked.MemoryBarrier()` between the store and the load. Explain the result with
   x86 TSO (store buffers) and, if you have an Arm64 machine, compare.
7. Compare `lock (obj)`, `System.Threading.Lock` (.NET 9+) and `SpinLock` for a tiny critical
   section at $T = 2$ and $T = $ cores.

## Measurable target

- False-sharing penalty >= 3x: `AdjacentSlots` vs `PaddedSlots` at the largest $T$.
- `PaddedSlots` and `LocalThenMerge` reach >= 70% parallel efficiency at all physical cores.
- Litmus test: nonzero $r1 = r2 = 0$ count without a barrier on x86; zero with it.
- Hardware dependency: core count, SMT, cache-line size and prefetcher pairing, NUMA, ISA
  memory model (x86 TSO vs Arm weak ordering).

## Deliverable

`REPORT.md` with the scaling table/plot, the efficiency column, the litmus counts and the lock
comparison.

## Readings

CS:APP 3e 12.3-12.7; H&P 6e ch 5; Stallings 8e ch 17-18; MOS 4e ch 2, 8; Richter 4e ch 26-27,
29-30; Albahari ch 14, 22-23; Wagner items 35-42; Alls ch 14-15; Watson 2e ch 4; Fabian ch 10;
Fog optimizing_cpp §11; Duffy ch 10; BOTR `threading.md`.
