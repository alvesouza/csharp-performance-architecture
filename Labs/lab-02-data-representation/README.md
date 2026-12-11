# Lab 02 - Data representation and bit-level tricks

> **Unit** - `rules/02_data-representation.md` · **Deck** - `Aula/class-02/class-02-data-representation.pdf`
> **Code** - `Labs/Bench/Lab02/` · **Model** - MIT 6.172 L3 (Bit Hacks); Cornell CS 3410 wk 1-2

## Goal

See how the choice of bit-level algorithm, and the presence of a single hardware instruction,
changes cost by large factors, and read the disassembly that proves it.

## Setup

- New file `Bench/Lab02/PopCountBenchmarks.cs`, `[MemoryDiagnoser]`,
  `[DisassemblyDiagnoser(maxDepth: 1)]`.
- Input: `ulong[]` of 1,048,576 elements from `Random(42)`. Add a `[Params]` for the bit
  density (fraction of set bits, e.g. 0.1, 0.5, 0.9) because the Kernighan loop's cost depends
  on it.
- Each benchmark returns the total popcount; `[GlobalSetup]` checks all variants agree.

## Tasks

1. `Naive` (baseline): test all 64 bits with `(x >> i) & 1`.
2. `Kernighan`: `while (x != 0) { x &= x - 1; c++; }` (one iteration per set bit).
3. `Swar`: the parallel-sum bit hack (pairs, nibbles, bytes, then a multiply by
   `0x0101010101010101UL` and `>> 56`). Derive each mask in the report.
4. `Intrinsic`: `BitOperations.PopCount(x)`. Find the `popcnt` instruction in the disassembly
   (on Arm64 the JIT uses a NEON `cnt` sequence instead).
5. Side experiment (separate class): sum 1M values as `int` in `unchecked` vs `checked`
   context, and as `float`, `double`, `decimal`. Explain the `decimal` result from its
   representation (96-bit integer + scale, software arithmetic).
6. Explain in the report why `-x == ~x + 1` and why `int.MinValue` has no positive
   counterpart in two's complement.

## Measurable target

- `Swar` >= 4x faster than `Naive` (Ratio <= 0.25) at density 0.5.
- `Intrinsic` fastest of the four, with `popcnt` (x64) visible in the quoted disassembly.
- Hardware dependency: POPCNT support (every x64 CPU of the last decade has it; check
  `System.Runtime.Intrinsics.X86.Popcnt.X64.IsSupported`), branch predictor (Kernighan's loop
  exit is data-dependent).

## Deliverable

`REPORT.md` with the table across densities, the SWAR derivation, the disassembly excerpt and
the numeric-type side table.

## Readings

CS:APP 3e 2.1-2.4; Stallings 8e ch 9; Richter 4e ch 5, 15; Hejlsberg 4e ch 4;
`System.Numerics.BitOperations` docs.
