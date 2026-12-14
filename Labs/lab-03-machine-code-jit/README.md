# Lab 03 - Machine code, calling conventions and the JIT

> **Unit** - `rules/03_machine-code-jit.md` · **Deck** - `Aula/class-03/class-03-machine-code-jit.pdf`
> **Code** - `Labs/Bench/Lab03/` · **Model** - CMU 15-213 L3-6; MIT 6.172 L9 (What Compilers Can and Cannot Do)

## Goal

Watch the JIT turn an interface call in a hot loop into a type test plus an inlined body
(guarded devirtualization driven by Dynamic PGO), and measure what that is worth.

## Setup

- `Bench/Lab03/DevirtBenchmarks.cs` with an interface `IShape { double Area(); }`, a non-sealed
  `class Square : IShape`, a `sealed class SealedSquare : IShape`, and a third implementation
  for a mixed-type control.
- Arrays of 10,000 shapes. Benchmarks sum `Area()` over the array.
- A config class with two jobs: `Job.Default` (Dynamic PGO on, the default since .NET 8) and
  `Job.Default.WithEnvironmentVariable("DOTNET_TieredPGO", "0").AsBaseline()`. With a baseline
  job and no baseline method, the Ratio column compares each method's PGO-on run with its own
  PGO-off run.

## Tasks

1. `InterfaceMono`: `IShape[]` holding only `Square`.
2. `SealedDirect`: `SealedSquare[]`, call through the concrete sealed type (the JIT can
   devirtualize statically and inline).
3. `InterfaceMixed`: `IShape[]` with three types in random order (megamorphic site).
4. Run both jobs. In the PGO-on disassembly of `InterfaceMono`, find the method-table compare
   against `Square`, the inlined multiply, and the fallback interface call.
5. Dump the JIT output outside BenchmarkDotNet: `$env:DOTNET_JitDisasm="InterfaceMono"` and run
   a small console loop; compare Tier 0 and Tier 1 code (the dump prints both tiers).
6. Mark the hot method `[MethodImpl(MethodImplOptions.NoInlining)]` on `Area` and re-run:
   explain the change in terms of call overhead and lost optimizations after inlining.
7. Describe the x64 calling convention used by the JIT on your OS (argument registers,
   return register, callee-saved registers) from the prologue/epilogue you see.

## Measurable target

- Disassembly shows guarded devirtualization plus inlining for `InterfaceMono` with PGO on.
- `InterfaceMono` with PGO on >= 2x faster than `InterfaceMono` with PGO off (Ratio <= 0.5).
- `InterfaceMixed` gains less than `InterfaceMono`; explain why from the type profile.
- Hardware dependency: indirect branch predictor (it hides part of the virtual-call cost),
  so the ratio varies by CPU.

## Deliverable

`REPORT.md` with the two-job table, annotated disassembly excerpts (PGO off vs on) and the
calling-convention note.

## Readings

CS:APP 3e 3.1-3.8; Watson 2e ch 3; Kusswurm 2e ch 1-3; Fog optimizing_assembly §4,
optimizing_cpp §9, calling_conventions §6-7; Richter 4e ch 1; BOTR `clr-abi.md`; Toub, *Performance Improvements in
.NET 10* (JIT section).
