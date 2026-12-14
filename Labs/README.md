# Labs

One lab per unit. Each `lab-NN-<slug>/README.md` states the goal, setup, tasks, the
**measurable target**, the deliverable and the readings. Benchmark code lives in one
BenchmarkDotNet project, `Bench/`, one folder per lab (`Bench/Lab01/`, `Bench/Lab02/`, ...).
Labs that need a server, a load generator or a published executable (09, 13, 14) add their
own console project to `Labs.sln`.

| Lab | Unit | Measurable target (summary) |
|---|---|---|
| [lab-01-measurement](lab-01-measurement/README.md) | Measurement | CoV < 3%; L1/L2/L3/DRAM knees matched to the CPU's cache sizes |
| [lab-02-data-representation](lab-02-data-representation/README.md) | Bit tricks | SWAR popcount >= 4x naive; `popcnt` seen in the disassembly |
| [lab-03-machine-code-jit](lab-03-machine-code-jit/README.md) | JIT | Guarded devirtualization + inlining in the disassembly; >= 2x vs PGO off |
| [lab-04-pipelines-ilp](lab-04-pipelines-ilp/README.md) | ILP | CPE within 1.5x of the throughput bound; unrolled >= 3x `combine1` |
| [lab-05-branch-prediction](lab-05-branch-prediction/README.md) | Branches | Branch-free on random data measured against the sorted branchy loop and explained |
| [lab-06-memory-hierarchy](lab-06-memory-hierarchy/README.md) | Caches | Tiled ikj >= 5x ijk; memory mountain with visible plateaus |
| [lab-07-data-oriented-layout](lab-07-data-oriented-layout/README.md) | Layout | SoA vs class AoS measured and explained; 0 B allocated per frame |
| [lab-08-virtual-memory-allocation](lab-08-virtual-memory-allocation/README.md) | Allocation | >= 90% fewer bytes allocated; >= 2x throughput |
| [lab-09-gc-internals](lab-09-gc-internals/README.md) | GC | % time in GC < 5%; gen2 count -50%; WKS vs SVR vs DATAS compared |
| [lab-10-simd-intrinsics](lab-10-simd-intrinsics/README.md) | SIMD | `Vector256` int sum >= 6x scalar; within 20% of `TensorPrimitives` |
| [lab-11-multicore-memory-model](lab-11-multicore-memory-model/README.md) | Coherence | False-sharing penalty >= 3x; >= 70% parallel efficiency padded |
| [lab-12-lock-free](lab-12-lock-free/README.md) | Lock-free | SPSC ring measured against `ConcurrentQueue` and explained, 0 B/op, $10^8$-op stress test passes |
| [lab-13-os-io-async](lab-13-os-io-async/README.md) | I/O, async | No thread-pool starvation; >= 2x req/s; -80% allocations per request |
| [lab-14-aot-profiling-capstone](lab-14-aot-profiling-capstone/README.md) | Capstone | >= 3x end-to-end; AOT startup <= 1/3 JIT; before/after flame graphs |

Targets are hardware-dependent rules of thumb (syllabus research, section 6). State your CPU;
if a measured physical bound (Fog's instruction tables, your cache sizes, core count) says a
target is out of reach, say so in the report and adjust it with the reason.

## Build and run

Requirements: .NET SDK 10 (`dotnet --list-sdks`). .NET 11 is optional (only for comparisons
that depend on the newest JIT); this machine has SDKs 7, 8 and 10. .NET 8 reached end of
support on 2026-11-10.

```powershell
dotnet build -c Release Labs/Labs.sln
dotnet run -c Release --project Labs/Bench -- --filter "*Lab01*"     # one lab
dotnet run -c Release --project Labs/Bench -- --list flat              # list benchmarks
dotnet run -c Release --project Labs/Bench -- --filter "*Lab01*" --job short   # quick look, not for the report
```

Results land in `BenchmarkDotNet.Artifacts/` (gitignored). Copy the `*-report-github.md` file
you report on into `Labs/lab-NN-<slug>/results/`.

## BenchmarkDotNet conventions (every lab)

1. **Release only.** Never time a Debug build or code under a debugger; BenchmarkDotNet
   refuses non-optimized assemblies by default. Plug the laptop in, use the High performance
   power plan, close heavy applications.
2. **`[MemoryDiagnoser]` always on.** Report `Allocated` and `Alloc Ratio` with every result.
3. **`[DisassemblyDiagnoser(maxDepth: 1)]` whenever code generation is the subject**
   (labs 02-05, 07, 10, 11). Quote the relevant instructions in the report, not the whole dump.
   Outside BenchmarkDotNet: `$env:DOTNET_JitDisasm="MethodName"` (and
   `DOTNET_JitStdOutFile=<path>`) prints the JIT's assembly for a method.
4. **Ratios, not absolute times.** Mark one method `[Benchmark(Baseline = true)]` and report
   the `Ratio` column against it, from the same run. Absolute nanoseconds are machine noise
   to a reader on other hardware.
5. **Record the hardware.** The summary header prints the CPU model, core counts, OS and
   runtime; add the cache sizes (CPU-Z, Sysinternals `coreinfo`, or `lscpu` on Linux) and
   whether the CPU has AVX2 / AVX-512. Every target above depends on them.
6. **Inputs are fixed.** Generate data in `[GlobalSetup]` with a seeded `Random(42)`, and
   check that every variant returns the same result before timing (see
   `Bench/Lab01/SumBenchmarks.cs`). A fast wrong answer is not a result.
7. **Return or consume results** so the JIT cannot delete the work (return the value from
   the benchmark method; BenchmarkDotNet consumes it).
8. **Runtime knobs go in jobs, not code.** Compare configurations with
   `Job.Default.WithEnvironmentVariable("DOTNET_TieredPGO", "0")` or
   `.WithGcServer(true)`, declared in a config class, so they appear as columns in one table.
9. **Hardware counters** (branch mispredictions, cache misses): `[HardwareCounters(...)]`
   works on Windows only, from an elevated shell, with the `BenchmarkDotNet.Diagnostics.Windows`
   package (check the diagnosers page,
   <https://benchmarkdotnet.org/articles/configs/diagnosers.html>). On Linux use `perf stat`.
10. **Variance.** Read `StdDev` and `Error`; the coefficient of variation
    $\mathrm{CoV} = \sigma/\mu$ should be a few percent. If not, fix the environment before
    interpreting a ratio.

## Report template (`Labs/lab-NN-<slug>/REPORT.md`)

1. Hardware and software: CPU model, cores/threads, L1d/L2/L3 sizes, ISA extensions, OS,
   .NET version, power plan.
2. Hypothesis: what the architecture predicts, with the reading it comes from.
3. Results table (Ratio, Allocated, Alloc Ratio; extra columns the lab asks for).
4. Evidence: the disassembly lines, counters or traces that explain the ratio.
5. Verdict on the target: met / not met, and why (with the bound that limits it).

## Sample

`Bench/Lab01/SumBenchmarks.cs` sums an `int[]` three ways (array loop as baseline, span loop,
`Vector<int>`), with `[MemoryDiagnoser]`, `[DisassemblyDiagnoser]`, sizes from 4 KB to 64 MB
and a correctness gate in `[GlobalSetup]`. Copy its shape for the other labs.
