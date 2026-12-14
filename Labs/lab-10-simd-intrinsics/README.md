# Lab 10 - SIMD, hardware intrinsics and unsafe code

> **Unit** - `rules/10_simd-intrinsics.md` · **Deck** - `Aula/class-10/class-10-simd-intrinsics.pdf`
> **Code** - `Labs/Bench/Lab10/` · **Model** - MIT 6.172 L1 (vectorized matmul); Cornell CS 3410 wk 15

## Goal

Vectorize three reductions by hand, compare widths (128/256/512 bits), and check the result
against the BCL's own vectorized implementations.

## Setup

- `Bench/Lab10/SimdBenchmarks.cs`; data sized to stay in L2 (e.g. 64 KB of `int` and 256 KB
  of `byte`; adjust to your L2).
- Add the `System.Numerics.Tensors` package (for `TensorPrimitives`) to `Bench.csproj` when you
  start this lab.
- Print `Vector<int>.Count`, `Vector256.IsHardwareAccelerated`,
  `Vector512.IsHardwareAccelerated` in the report.

## Tasks

1. `Sum` over `int[]`: `ScalarSum` (baseline; the JIT does not auto-vectorize loops),
   `VectorTSum` (`Vector<int>`), `Vector256Sum` (explicit, with
   `Vector256.LoadUnsafe(ref r, (nuint)i)` and a scalar tail), `Vector512Sum` (guarded by
   `Vector512.IsHardwareAccelerated`), `TensorPrimitives.Sum`.
2. Use several vector accumulators in `Vector256Sum` (unit 04's lesson) and report the gain.
3. `Min`/`Max` over `int[]`: scalar vs `Vector256.Min/Max` with a final horizontal reduction.
4. `CountByte` over `byte[]`: scalar loop vs `Vector256.Equals` + `ExtractMostSignificantBits`
   + `BitOperations.PopCount`, vs `span.Count(value)` (`MemoryExtensions.Count`).
5. Compare widths on AVX-512 hardware: run with and without
   `DOTNET_EnableAVX512F=0` (as a job environment variable). Discuss frequency effects if seen.
6. Write one variant with `unsafe` pointers and `fixed`, and one with
   `MemoryMarshal.GetReference` + `Unsafe.Add`; check that both disassemble to the same loop
   without bounds checks.

## Measurable target

- `Vector256Sum` >= 6x `ScalarSum` for `int` (Ratio <= 0.167).
- Hand-written versions within 20% of `TensorPrimitives.Sum` and `span.Count`.
- A measured `Vector512` vs `Vector256` comparison on AVX-512 hardware (or a statement that
  the CPU lacks AVX-512).
- Hardware dependency: SIMD ISA (SSE/AVX2/AVX-512/NEON), L2 size, frequency licences.

## Deliverable

`REPORT.md` with the three tables, the ISA flags, and one annotated vector loop from the
disassembly.

## Readings

H&P 6e ch 4; Kusswurm 2e ch 4, 8, 12, 15; Fog optimizing_cpp §13-14, optimizing_assembly §13;
MS Learn SIMD <https://learn.microsoft.com/en-us/dotnet/standard/simd>; vectorization
guidelines <https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/vectorization-guidelines.md>;
BOTR `vectors-and-intrinsics.md`; Hejlsberg 4e ch 18; Watson 2e ch 6 (SIMD).
