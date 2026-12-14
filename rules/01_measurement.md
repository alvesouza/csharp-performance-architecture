# Unit 01 - Measurement and the performance model

> **Class** - 01 (deck: Aula/class-01/class-01-measurement.pdf; lab: Labs/lab-01-measurement/)
> **Main book** - CS:APP 3e §1.9 (Important Themes: Amdahl's law), §5.2 (Expressing Program Performance); Watson 2e ch 1 (Performance Measurement and Tools)
> **Other refs** - H&P 6e ch 1 (Fundamentals of Quantitative Design); Alls ch 5 (Application Profiling and Tracing); Kokosa 2e ch 3 (Memory Measurements); Fog OC §17 (Testing speed), OA §18 (Measuring performance); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 1 (Introducing Benchmarking), Ch. 2 (Common Benchmarking Pitfalls), Ch. 3 (How Environment Affects Performance), Ch. 4 (Statistics for Performance Engineers), Ch. 9 (Hardware and Software Timers); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 2 (Measuring Performance); Gregg, *Systems Performance* 2e (2021) Ch. 2 (Methodologies), Ch. 12 (Benchmarking); BenchmarkDotNet docs <https://benchmarkdotnet.org/articles/overview.html>; dotnet/performance microbenchmark guidelines <https://github.com/dotnet/performance/blob/main/docs/microbenchmark-design-guidelines.md> **[unverified URL]**
> **Model course** - MIT 6.172 L1 (Intro & Matrix Multiplication), L10 (Measurement and Timing); CMU 15-213 L15 (Code Optimization, the CPE part)

---
## Learning goals

- State a performance claim as a **ratio against a baseline in the same run**, with its hardware, runtime and dispersion.
- Model a loop's cost with CPE and a program's speedup with Amdahl's law; predict the ceiling before optimizing.
- Explain why a `Stopwatch` loop misleads (tiering, dead-code elimination, GC, timer resolution, frequency scaling).
- Write a correct BenchmarkDotNet benchmark: Release build, `[Params]`, `Baseline = true`, `[MemoryDiagnoser]`, a consumed result.
- Read the BenchmarkDotNet summary: Mean, Error (half-width of the 99.9% CI), StdDev, Median, Ratio, RatioSD, Allocated, Gen0.
- Identify the L1/L2/L3/DRAM "knees" in ns/element vs. working-set size and match them to the CPU's published cache sizes.

## Key concepts

**Latency vs. throughput.** Latency = time for one operation from start to finish; throughput = operations completed per unit time. Pipelined and parallel hardware raises throughput without lowering latency, so "how long does one call take" and "how many per second" are different questions with different fixes.

**Cycles per element (CPE)** (CS:APP §5.2). For a loop over $n$ elements, fit
$$T(n) \approx a + \text{CPE}\cdot n,$$
where $a$ is the fixed overhead (call, setup) and CPE is the slope. CPE is the right unit for loop work because it is independent of $n$ and comparable to instruction latencies (unit 04). With time instead of cycles: ns/element $=\text{CPE}/f$ at clock frequency $f$ - which is only meaningful if $f$ is stable.

**Amdahl's law** (CS:APP §1.9.1). If a fraction $\alpha$ of the time is sped up by a factor $k$:
$$S = \frac{1}{(1-\alpha) + \alpha/k}, \qquad S_\infty = \frac{1}{1-\alpha}.$$
Example: $\alpha = 0.6$, $k = 3$ gives $S = 1/(0.4 + 0.2) \approx 1.67$. Profile first; a $10\times$ win on 5% of the time buys under 5%.

**Sources of noise.** Dynamic frequency (turbo, thermal throttling, power plans), SMT siblings sharing a core, other processes, interrupts, ASLR and code alignment, the GC running inside the measured interval, page faults on first touch, JIT tier changes. Fog OC §17 and OA §18 list the hardware-side ones; Akinshin Ch. 3 catalogues runtime, OS and hardware effects with case studies.

**Tiered compilation and warm-up.** A .NET method first runs as Tier0 (fast JIT, few optimizations). After enough calls it is recompiled at Tier1 (full optimization). Since .NET 8, Dynamic PGO is on by default: an instrumented tier collects type and branch profiles that Tier1 uses (guarded devirtualization, hot/cold layout). Methods with loops can be promoted mid-loop by **on-stack replacement (OSR)**. Consequence: the first thousands of calls measure a different program. BenchmarkDotNet runs pilot and warm-up iterations before the measured ones.

**Why a `Stopwatch` loop lies.**
1. It measures Tier0 code or a mix of tiers.
2. If the result is unused, the JIT may delete the work (dead-code elimination).
3. A loop with constant inputs may be folded at JIT time.
4. A GC triggered by earlier code lands inside your interval.
5. One run gives no dispersion, so no way to tell a 5% change from noise.

**BenchmarkDotNet (BDN) model.** Each benchmark runs in a separate, generated process (a *job*: runtime, JIT, GC mode, environment variables). BDN picks an invocation count so one iteration lasts long enough for the timer resolution, runs warm-up iterations, then many measured iterations, removes outliers, and reports statistics. Key attributes:
- `[Benchmark(Baseline = true)]` - adds **Ratio** and **RatioSD** columns; always report the ratio.
- `[Params(...)]` / `[ParamsSource]` - a sweep axis (sizes, modes).
- `[GlobalSetup]` - allocation and data generation outside the timed region. `[IterationSetup]` disables the invocation batching, so use it only for benchmarks that run 100 ms or more per invocation.
- `[MemoryDiagnoser]` - bytes allocated per operation and GC counts per 1,000 operations.
- `[DisassemblyDiagnoser(maxDepth: n)]` - the JIT's final assembly for the benchmark and its callees.
- `[HardwareCounters(...)]` - PMU counters (Windows: ETW, run as administrator).
- Return the computed value from the benchmark method: BDN consumes it, so the JIT cannot remove the work.

**Statistics to read.** Mean and Median (prefer the median when the distribution is skewed), StdDev, Error (half of the 99.9% confidence interval), and the coefficient of variation $\text{CV} = \sigma/\mu$. The lab target is $\text{CV} < 3\%$; if you cannot reach it, the machine is too noisy for the effect you are chasing.

**Allocation is a performance number.** `Allocated` from `[MemoryDiagnoser]` is deterministic (not noisy) for a given code path, so it is the cleanest regression signal you have.

**The memory-size sweep.** Summing an `int[]` while doubling its size shows flat ns/element while the array fits in L1, then a step at each cache capacity, then DRAM bandwidth. The knees are the empirical cache sizes; units 04 and 06 explain the plateaus.

## Common pitfalls

- Running in Debug or under a debugger. BDN refuses non-optimized assemblies by default; never override that.
- Reporting absolute times from a laptop on battery; reporting a ratio without the CPU model and runtime version.
- Comparing numbers from two different runs or machines instead of two methods in one run.
- Allocating or generating random data inside the benchmark method (it is then part of what you measure).
- A benchmark that returns `void` and whose work the JIT can prove unused.
- `[IterationSetup]` on a microbenchmark: invocation batching is turned off and the timer overhead dominates.
- Concluding from Mean alone when StdDev is of the same order as the difference.
- Believing a microbenchmark speedup survives in the application: check with a profiler and Amdahl (unit 14).
- Forgetting that `[Params]` values multiply: 4 sizes × 3 methods × 2 runtimes = 24 benchmarks.

## Code patterns

Minimal correct benchmark (see `Labs/Bench/Lab01/SumBenchmarks.cs` for the full sample):

```csharp
using BenchmarkDotNet.Attributes;

[MemoryDiagnoser]
public class SumBenchmarks
{
    [Params(1_024, 1_048_576)] public int N;
    private int[] _data = [];

    [GlobalSetup]
    public void Setup() => _data = Enumerable.Range(0, N).ToArray();

    [Benchmark(Baseline = true)]
    public int ArrayLoop()
    {
        int sum = 0;
        int[] d = _data;
        for (int i = 0; i < d.Length; i++) sum += d[i];
        return sum;               // returned => consumed => not eliminated
    }
}
```

Entry point and command lines (always `-c Release`):

```csharp
// Program.cs
BenchmarkSwitcher.FromAssembly(typeof(Program).Assembly).Run(args);

// dotnet run -c Release --project Bench -- --filter "*SumBenchmarks*"
// dotnet run -c Release --project Bench -- --filter "*Sum*" --runtimes net8.0 net10.0
// dotnet run -c Release --project Bench -- --list flat
```

The anti-pattern, for contrast (do not use for conclusions):

```csharp
var sw = Stopwatch.StartNew();
for (int r = 0; r < 1000; r++) Sum(data);  // result discarded, Tier0 first, no statistics
Console.WriteLine(sw.Elapsed);              // one number, no dispersion, no baseline
```

Amdahl as a sanity check before optimizing:

```csharp
static double Amdahl(double alpha, double k) => 1.0 / ((1 - alpha) + alpha / k);
// Amdahl(0.6, 3) ≈ 1.67 ; Amdahl(0.05, 10) ≈ 1.047
```

## Self-check questions

1. A loop takes $T(n) = 200 + 1.5n$ cycles. What is its CPE, and at what $n$ does the overhead fall below 1% of the total?
2. A profiler shows 30% of time in parsing. What is the best possible overall speedup from making parsing infinitely fast?
3. Name four distinct reasons a `Stopwatch` loop around a method can report a wrong time, and the BDN mechanism that removes each.
4. Why is `Ratio` from one run more trustworthy than two Means from two runs?
5. What changes in the generated code between Tier0 and Tier1, and why does Dynamic PGO make warm-up even more important since .NET 8?
6. When is `[IterationSetup]` the right choice, and what does it cost?
7. In the array-sum sweep, why does ns/element step up at roughly the L2 and L3 capacities rather than exactly at them?
8. Why is the `Allocated` column a better regression signal than `Mean`?
