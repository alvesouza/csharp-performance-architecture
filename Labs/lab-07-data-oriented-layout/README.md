# Lab 07 - Data-oriented layout and value types

> **Unit** - `rules/07_data-oriented-layout.md` · **Deck** - `Aula/class-07/class-07-data-oriented-layout.pdf`
> **Code** - `Labs/Bench/Lab07/` · **Model** - Fabian, *Data-Oriented Design* ch 1, 4, 8

## Goal

Measure what an object header, a reference and a scattered heap cost in a hot update loop,
and remove them by changing the data layout, not the algorithm.

## Setup

- `Bench/Lab07/ParticleBenchmarks.cs`, 1,000,000 particles with position, velocity (and,
  for the AoS versions, a few cold fields such as `Id`, `Color`, `Lifetime`).
- One "frame" = `x += vx * dt; y += vy * dt;` for every particle.
- `[MemoryDiagnoser]` (per-frame allocation must be 0), `[DisassemblyDiagnoser(maxDepth: 1)]`.

## Tasks

1. `ClassAoS` (baseline): `ParticleClass[]` of heap objects, allocated in order.
2. `ClassAoSShuffled`: same objects, array shuffled after allocation so neighbours in the array
   are far apart on the heap (pointer chasing).
3. `StructAoS`: `ParticleStruct[]`; iterate with `ref var p = ref span[i]` (no copies).
4. `SoA`: separate `float[] x, y, vx, vy` (hot fields only); then a `Vector<float>` version of
   the SoA update.
5. Measure object size: allocate 1M `ParticleClass` and divide the change in
   `GC.GetAllocatedBytesForCurrentThread()` by 1M; compare with `Unsafe.SizeOf<ParticleStruct>()`.
   Account for the header, the method-table pointer, padding and the array's reference slot.
6. Boxing: sum the particles through an `IComparable`/`object`-typed helper vs a generic
   method constrained to `struct`; show the allocation in the `Allocated` column.
7. Reorder the struct's fields and apply `[StructLayout(LayoutKind.Sequential, Pack = 1)]` vs
   the default; report `Unsafe.SizeOf` and the effect on the loop.

## Measurable target

- `SoA`, `StructAoS` and `ClassAoSShuffled` measured against `ClassAoS` (Ratio column, with its
  error) and 0 B allocated per frame. Each ratio is compared in `REPORT.md` with the bytes-per-particle
  prediction (deck 07, Proposition 2: 24/48 = 0.50 for the struct array, 16/48 = 0.33 for SoA) and the
  gap explained. There is no fixed speed-up to reach: on the course's i7-9750H (deck 07, "Empirical
  side 3") `SoA` reached 0.44 (3.76 vs 8.62 ms) and `StructAoS` 0.56 (4.71 ms), above the predicted
  0.33 and 0.50 because the loops are not purely bandwidth-bound. Report your ratios; a `SoA` that
  misses 0.33 with a correct explanation meets the target.
- `ClassAoSShuffled` slower than `ClassAoS`; quantify how much locality of allocation saved.
- Hardware dependency: cache sizes (1M particles do not fit in L2), SIMD width for the
  vectorized SoA.

## Deliverable

`REPORT.md` with the table, a bytes-per-particle accounting for each layout, and the boxing
result.

## Readings

Fabian ch 1, 4, 8, 9 (and 15 Hardware); Kokosa 2e ch 4, 13; Richter 4e ch 5; Wagner items
3-5; Hejlsberg 4e ch 11; Alls ch 3; CS:APP 3e 3.9; Watson 2e ch 5.
