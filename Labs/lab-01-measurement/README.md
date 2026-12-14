# Lab 01 - Measurement and the performance model

> **Unit** - `rules/01_measurement.md` · **Deck** - `Aula/class-01/class-01-measurement.pdf`
> **Code** - `Labs/Bench/Lab01/SumBenchmarks.cs` (provided) · **Model** - MIT 6.172 L1, L10

## Goal

Learn to produce a trustworthy measurement before optimizing anything, and see the memory
hierarchy for the first time: the cost per element of a simple sum changes as the array
outgrows each cache level.

## Setup

- Build: `dotnet build -c Release Labs/Labs.sln`.
- Record CPU model, core count, L1d/L2/L3 sizes (CPU-Z or `coreinfo`; `lscpu` on Linux),
  power plan. The knees you look for sit at those sizes.
- `SumBenchmarks` already has three variants (`ArrayLoop` baseline, `SpanLoop`, `VectorT`) and
  sizes 4 KB, 256 KB, 4 MB, 64 MB.

## Tasks

1. Run `dotnet run -c Release --project Labs/Bench -- --filter "*SumBenchmarks*"`. Read every
   column of the summary (Mean, Error, StdDev, Ratio, Allocated) and the header (CPU, runtime,
   job). Explain in two sentences what `Error` is (half of the 99.9% confidence interval).
2. Extend `[Params]` to a sweep of powers of two from 1,024 to 268,435,456 elements (4 KB to
   1 GB of `int`). Compute ns/element $= \text{Mean}/N$ for each size and plot it against
   $\log_2(\text{bytes})$. Mark the L1, L2, L3 sizes on the plot.
3. Compute the coefficient of variation $\mathrm{CoV}=\sigma/\mu$ (StdDev / Mean) for each row.
   If any row is above 3%, find the cause (background load, power plan, turbo, thermal) and
   re-run.
4. Write a naive harness: one `Stopwatch` around a single call of `ArrayLoop` on a fresh
   process, then around the 100th call. Compare both with BenchmarkDotNet's number and explain
   the gap with tiered compilation (Tier 0, OSR, Tier 1 with Dynamic PGO). Repeat with
   `$env:DOTNET_TieredCompilation="0"` and explain what changed.
5. Amdahl: suppose the sum is a fraction $p=0.3$ of a program's time and `VectorT` gives a
   speedup $k$ (your measured Ratio inverse at the L1 size). Compute the overall speedup
   $S = 1/((1-p) + p/k)$ and the limit as $k \to \infty$.

## Measurable target

- CoV < 3% for every size in the sweep (StdDev / Mean from the summary).
- The L1 / L2 / L3 / DRAM knees of ns/element identified, each bracketed by the two sizes that
  straddle the published cache capacity of your CPU.
- Hardware dependency: cache sizes, hardware prefetchers, turbo behaviour, SIMD width (the
  `VectorT` ratio depends on AVX2 vs AVX-512 vs NEON).

## Deliverable

`Labs/lab-01-measurement/REPORT.md` (template in `Labs/README.md`) with the plot, the CoV
column, the Stopwatch-vs-BenchmarkDotNet comparison and the Amdahl calculation;
`results/` with the GitHub-markdown report.

## Readings

CS:APP 3e 1.9, 5.2; Watson 2e ch 1 (Performance Measurement and Tools); H&P 6e ch 1;
Alls ch 5; Kokosa 2e ch 3; Fog optimizing_cpp §17, optimizing_assembly §18; Akinshin, *Pro .NET Benchmarking* ch 2-4;
BenchmarkDotNet docs <https://benchmarkdotnet.org/articles/overview.html>.
