# Unit 14 - Whole-program performance: linking, startup, AOT and profiling (capstone)

> **Class** - 14 (deck: Aula/class-14/class-14-aot-profiling-capstone.pdf; lab: Labs/lab-14-aot-profiling-capstone/)
> **Main book** - CS:APP 3e ch 7 Linking, 5.14 Identifying and Eliminating Performance Bottlenecks; Watson 2e ch 3 JIT Compilation, ch 8 ETW Events
> **Other refs** - Richter 4e ch 1 The CLR's Execution Model, ch 2 Building, Packaging, Deploying, and Administering Applications and Types; MS Learn *Native AOT deployment* <https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/>; MS Learn *dotnet-trace* <https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-trace>; PerfView <https://github.com/microsoft/perfview>; BOTR `readytorun-overview.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>; Toub, *Performance Improvements in .NET 10* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/> and *in .NET 11* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/>; Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024, on disk; free: <https://github.com/dendibakh/perf-book>) Ch. 4 (Terminology and Metrics in Performance Analysis), Ch. 5 (Performance Analysis Approaches), Ch. 6 (CPU Features for Performance Analysis: Top-down Microarchitecture Analysis, sampling, skid), Ch. 7 (Overview of Performance Analysis Tools: §7.5 Flame Graphs, §7.6 Event Tracing for Windows), Ch. 11 (Machine Code Layout Optimizations); Gregg, *Systems Performance* 2e (2021) Ch. 6 (CPUs), Ch. 13 (perf); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 5 (Performance Analysis and Performance Testing), Ch. 6 (Diagnostic Tools)
> **Model course** - CMU 15-213 L7 (Linking); MIT 6.172 L19-22 (Leiserchess, Tuning a TSP Algorithm, Graph Optimization: whole-program tuning projects)

---

## Learning goals

- Explain linking and loading (symbol resolution, relocation, static vs dynamic, lazy binding) and map each step to .NET: assembly loading, JIT stubs, ReadyToRun fix-ups, Native AOT.
- Compare JIT (tiered + Dynamic PGO), ReadyToRun and Native AOT on startup time, working set, binary size and steady-state throughput, and choose per workload.
- Make an application AOT- and trim-compatible (source generators, no runtime codegen, analyzer warnings at zero).
- Profile CPU with sampling profilers (PerfView, `dotnet-trace`, `perf`), read flame graphs, and use Amdahl's law to decide what to fix.
- Run the full loop on a realistic program: profile → hypothesize → change one thing → re-measure → record, with every claim backed by a ratio vs. baseline.

## Key concepts

**Linking (CS:APP ch 7).** The linker resolves each symbol reference to one definition and **relocates** code and data to final addresses. *Static* linking copies library code into the executable (dead-code elimination drops unreferenced sections); *dynamic* linking defers that to load or run time through position-independent code, the GOT and PLT stubs with **lazy binding** (first call goes through the resolver, later calls jump directly). The loader maps segments and starts at the entry point.

**The .NET analogue (Richter ch 1-2; Watson ch 3).** Assemblies are loaded on first use; each method starts as a stub (precode) that triggers the JIT on first call, then is back-patched to the compiled code — lazy binding for code generation. Costs at startup: assembly loading, type loading, and JIT time for every method touched.

**Tiered compilation and Dynamic PGO.** Tier0: fast, minimally optimized code. Methods called often enough (or loops, via **OSR**, on-stack replacement) are re-jitted; with **Dynamic PGO** (default since .NET 8) hot tier0 code is first instrumented to record types at virtual/interface call sites, branch frequencies and more, then tier1 uses that profile for guarded devirtualization, inlining and hot/cold layout. Knobs for experiments: `TieredPGO`, `TieredCompilation`, `DOTNET_TC_QuickJitForLoops`, `DOTNET_ReadyToRun=0`.

**ReadyToRun (BOTR `readytorun-overview.md`).** Precompiled native code stored in the IL assembly, version-resilient through indirection cells fixed up at run time. Startup improves (less JIT); hot methods are still re-jitted at tier1 with PGO, so steady state stays JIT-quality. Larger files.

**Native AOT (MS Learn).** The whole program plus runtime is compiled ahead of time and statically linked into one native executable, after **trimming** away unreachable code. Benefits: fast startup, smaller working set, no JIT at run time, single file. Limits: no runtime code generation (`Reflection.Emit`, dynamic assembly loading), reflection only on what the trimmer can see or is annotated, no Dynamic PGO (code is fixed at publish time, so steady-state throughput can be lower than JIT + PGO), one build per OS/architecture, a native toolchain is required. Analyzer warnings flag problems: IL2026 (`RequiresUnreferencedCode`), IL3050 (`RequiresDynamicCode`). Use source generators: `System.Text.Json` (`JsonSerializerContext`), `[GeneratedRegex]`, `[LibraryImport]`, configuration binding.

**Code size and the front end.** Every value-type generic instantiation gets its own native code (reference types share one canonical copy); aggressive inlining and unrolling grow code. Once the hot code exceeds the I-cache / µop cache / iTLB, front-end stalls appear even though each method looks fast alone (Bakhvalov 2e Ch. 6, §6.1 Top-down Microarchitecture Analysis: Frontend Bound; Ch. 11 Machine Code Layout Optimizations).

**Sampling profilers.** A timer or PMU-overflow interrupt records the instruction pointer and call stack every period; samples are proportional to time spent, so the result is statistical (enough samples, beware skid and inlined frames). *Exclusive* time = samples in the function itself; *inclusive* = including callees. **Flame graph**: width = share of samples, vertical = stack depth, horizontal order is alphabetical, not time. Tools: PerfView (ETW on Windows; CPU stacks, GCStats, JITStats; Watson ch 8 explains the ETW events), `dotnet-trace` (EventPipe, cross-platform; profiles such as `dotnet-sampled-thread-time`; `collect-linux` uses perf_events on Linux 6.4+ with .NET 10+, per MS Learn), Linux `perf` with `DOTNET_PerfMapEnabled=1` so JIT-compiled frames get names. PMU counters (cycles, instructions, cache and branch misses) via `perf stat` or BenchmarkDotNet's `[HardwareCounters]` (Windows, admin).

**Choosing what to fix (CS:APP 5.14).** Amdahl: speeding a part that takes fraction $\alpha$ of the time by factor $k$ gives $S = \dfrac{1}{(1-\alpha) + \alpha/k}$; a 10x win on 10% of the runtime is worth at most about 1.1x overall. Profile the whole program first, then micro-benchmark the hot spot in isolation, then confirm end to end.

**Capstone discipline.** One hypothesis per change, a written prediction ("removing the per-line `Split` should cut allocations by most of the GC time"), the measurement, and the verdict. Keep the baseline runnable for the whole project; report end-to-end throughput, startup, peak working set and % time in GC side by side, with CPU model, OS, runtime version and deployment mode.

## Common pitfalls

- Optimizing from a micro-benchmark without a whole-program profile: the hot spot moved, or was never hot.
- Profiling a Debug build, or a run so short that tier0 code and JIT time dominate the samples.
- Reading a flame graph's x-axis as time.
- Missing symbols: `perf` without the perf map shows anonymous JIT frames; PerfView without symbol resolution shows `?!?`.
- Turning on Native AOT and expecting higher steady-state throughput: startup and memory improve, peak throughput may not.
- Suppressing trim/AOT warnings instead of fixing them; reflection-based JSON serialization silently losing members after trimming.
- Measuring startup once: cold (first run after boot, file cache empty) and warm starts differ a lot; report which.
- Changing several things at once, so no change can be credited or blamed.

## Code patterns

Deployment variants (each is a separate measured configuration):

```xml
<!-- Native AOT -->
<PropertyGroup>
  <PublishAot>true</PublishAot>
  <InvariantGlobalization>true</InvariantGlobalization>
  <IsAotCompatible>true</IsAotCompatible>   <!-- turns on trim/AOT analyzers for the project -->
</PropertyGroup>
```

```bash
dotnet publish -c Release -r linux-x64                              # with PublishAot=true: native executable
dotnet publish -c Release -r linux-x64 -p:PublishReadyToRun=true   # R2R, still JIT + PGO at run time
DOTNET_TieredPGO=0 ./app                                            # JIT without Dynamic PGO, for comparison
```

Reflection-free JSON for AOT and trimming:

```csharp
using System.Text.Json;
using System.Text.Json.Serialization;

public sealed record LogEntry(DateTime Timestamp, string Level, string Message, int DurationMs);

[JsonSerializable(typeof(LogEntry))]
internal partial class LogJsonContext : JsonSerializerContext { }

static LogEntry? ParseLine(ReadOnlySpan<byte> utf8Line) =>
    JsonSerializer.Deserialize(utf8Line, LogJsonContext.Default.LogEntry);
```

Profiling commands:

```bash
# Windows: PerfView CPU stacks + GC/JIT stats (ETW)
PerfView.exe /GCCollectOnly collect          # GC-only trace, low overhead
PerfView.exe /ThreadTime collect             # CPU + blocked time

# Cross-platform: EventPipe sampling, open in PerfView or speedscope
dotnet-trace collect --profile dotnet-sampled-thread-time --format Speedscope -- ./bin/Release/net10.0/app input.log

# Linux: perf with named JIT frames, then a flame graph
DOTNET_PerfMapEnabled=1 perf record -F 999 -g ./app input.log
perf script > out.perf                        # feed to a flame-graph tool
perf stat -e cycles,instructions,cache-misses,branch-misses ./app input.log
```

Startup measured from inside the process (complement with external wall-clock runs):

```csharp
using System.Diagnostics;

var sinceStart = DateTime.Now - Process.GetCurrentProcess().StartTime;
Console.Error.WriteLine($"main entered after {sinceStart.TotalMilliseconds:F1} ms; " +
                        $"working set {Environment.WorkingSet / 1024 / 1024} MiB");
```

## Self-check questions

1. Map static linking, dynamic linking with lazy binding, and relocation onto Native AOT, the JIT's method stubs, and ReadyToRun fix-ups.
2. Why can a Native AOT build start faster but run its hot loop slower than the JIT build of the same code?
3. What does Dynamic PGO record at tier0, and which optimizations at tier1 depend on it?
4. A profile shows 40% of samples in JSON parsing. Using Amdahl's law, what is the best end-to-end speedup from making parsing infinitely fast?
5. What is the difference between inclusive and exclusive time, and how do they appear in a flame graph?
6. List three things that break under trimming/AOT and the source-generator or annotation that fixes each.
7. Why must a profile come from a Release build that has run long enough, and how do you check that tier1 code was sampled?
8. Your change improved the micro-benchmark 3x but the end-to-end run only 5%. Give two explanations and the measurement that separates them.
