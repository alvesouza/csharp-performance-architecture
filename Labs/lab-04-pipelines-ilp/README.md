# Lab 04 - Pipelines, ILP and the code-optimization playbook

> **Unit** - `rules/04_pipelines-ilp.md` · **Deck** - `Aula/class-04/class-04-pipelines-ilp.pdf`
> **Code** - `Labs/Bench/Lab04/` · **Model** - CMU 15-213 L15 (Code Optimization); MIT 6.172 L2

## Goal

Port the CS:APP chapter 5 running example to C# and move from a latency-bound loop to a
throughput-bound one, predicting each step's cycles per element (CPE) before measuring it.

## Setup

- `Bench/Lab04/CombineBenchmarks.cs`: a `Vec` class wrapping `double[]` with `Length` and
  `Get(int i, out double v)` (bounds-checked, like CS:APP's `get_vec_element`).
- Operations: sum and product (two `[Params]` values or two classes). Size $N$ small enough to
  stay in L1 (e.g. 1,000 doubles) so memory is not the bottleneck.
- Latency and throughput of `vaddsd`/`vmulsd` for your core from Fog's *instruction tables*
  (`Livros/instruction_tables.pdf`, version 2025-09-20; also free at <https://www.agner.org/optimize/>).

## Tasks

1. `Combine1` (baseline): calls `Length` in the loop condition and `Get` per element.
2. `Combine2`: hoist `Length`. `Combine3`: index the array directly (bounds checks removed by
   the `i < span.Length` pattern). `Combine4`: accumulate in a local instead of a field.
3. `Combine5`: 2x1 unrolling. `Combine6`: 2x2 (two accumulators). Then $k \times k$ for
   $k = 4, 8$; a 4x4 version is required.
4. Convert each mean to CPE: $\mathrm{CPE} = t \cdot f / N$ with $t$ the time per call and $f$
   the core clock. Fix or measure $f$ (turbo makes this uncertain; state what you assumed).
5. Predict each CPE from the bounds: latency bound $= L$ for one accumulator; throughput bound
   $= 1/(\text{issue rate})$; with $k$ accumulators the limit is $\max(L/k,\ 1/\text{rate})$.
6. Check the disassembly of `Combine3` for a bounds check that should have gone; if present,
   explain which pattern defeated the JIT.
7. Floating-point addition is not associative: the JIT will not reassociate for you, and the
   multi-accumulator results differ in the last bits. Compare against `Combine4` with a
   relative tolerance, not equality.

## Measurable target

- Best version's CPE within 1.5x of the throughput bound predicted from Fog's tables.
- 4x4 unrolled >= 3x faster than `Combine1` (Ratio <= 0.33).
- Hardware dependency: FP add/mul latency and port count of your core; clock frequency.

## Deliverable

`REPORT.md` with a table: version, Ratio, measured CPE, predicted CPE, bound that applies.

## Readings

CS:APP 3e 4.4, 5.1-5.12; H&P 6e ch 3 and App. C; Stallings 8e ch 12, 14; Fog
microarchitecture §2 and the chapter for your core; Fog optimizing_cpp §12; Bakhvalov 2e ch 3 and §9.1.
