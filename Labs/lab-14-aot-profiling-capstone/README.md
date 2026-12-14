# Lab 14 - Whole-program performance: linking, startup, AOT and profiling (capstone)

> **Unit** - `rules/14_aot-profiling-capstone.md` · **Deck** - `Aula/class-14/class-14-aot-profiling-capstone.pdf`
> **Code** - new project `Labs/Lab14.LogAgg/` (add to `Labs.sln`) · **Model** - CMU 15-213 L7 (Linking); MIT 6.172 L19-22 (whole-program tuning)

## Goal

Take a realistic tool from naive to fast with the full loop: profile, hypothesize, change one
thing, re-measure. Then ship it three ways (JIT, ReadyToRun, Native AOT) and compare startup
and footprint.

## Setup

- A generator writes a ~1 GB JSON Lines log (`{"ts":"...","level":"INFO","svc":"svc-17",
  "latency_ms":123,"path":"/api/x"}` per line), seeded so runs are reproducible.
- `Lab14.LogAgg` reads it and prints, per service and level, count, mean and p99 latency.
- Naive version: `File.ReadAllLines`, `JsonSerializer.Deserialize<Dictionary<string, object>>`
  per line, LINQ `GroupBy`, `OrderBy` for percentiles.
- Tools: `dotnet-trace` (`--profile dotnet-sampled-thread-time`, `--format speedscope`),
  PerfView on Windows, `perf` + `dotnet-trace collect-linux` on Linux (.NET 10+, kernel 6.4+).

## Tasks

1. Measure the naive version end to end (wall time, peak working set, GC counts) three times.
2. Profile it; produce a flame graph (speedscope or PerfView). Write down the top three costs.
3. Iterate, one hypothesis per step, re-profiling each time. Candidate changes, from the units:
   a typed source-generated `JsonSerializerContext` or `Utf8JsonReader` over pooled buffers
   (08, 13); `RandomAccess`/`FileStream` with large reads or Pipelines (13); struct aggregates
   in `Dictionary` with `CollectionsMarshal.GetValueRefOrAddDefault` (07); vectorized newline
   search via `IndexOf` (10); chunked parallel parsing with per-thread aggregates merged at the
   end (11); a streaming quantile or histogram instead of sorting (algorithmic).
4. Publish three builds: framework-dependent JIT, `-p:PublishReadyToRun=true`, and
   `-p:PublishAot=true` (needs the source-generated JSON context; on Windows, the C++ build
   tools for the native linker). Measure startup on a tiny input (e.g. 1,000 lines) and peak
   working set, 10 runs each.
5. Compare executable size and note what trimming removed; check AOT warnings
   (`IL2xxx`/`IL3xxx`) and fix each one.
6. Discuss when JIT with Dynamic PGO beats AOT on steady-state throughput, with your numbers.

## Measurable target

- >= 3x end-to-end throughput vs the naive version on the 1 GB input.
- Native AOT startup <= 1/3 of JIT startup, and lower peak working set.
- A written report with before/after flame graphs.
- Hardware dependency: disk (put the file on SSD and report whether the page cache was warm),
  core count, RAM.

## Deliverable

`REPORT.md`: the change log (hypothesis, change, measured effect, kept or reverted), flame
graphs before/after, the JIT/R2R/AOT table, and a final paragraph on which architecture
lessons paid off.

## Readings

CS:APP 3e ch 7, 5.14; Watson 2e ch 3, 8; Richter 4e ch 1-2; MS Learn Native AOT
<https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/> and dotnet-trace
<https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-trace>; BOTR
`readytorun-overview.md`; Toub, *Performance Improvements in .NET 10* and *in .NET 11*;
Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e ch 5-7, 11 (on disk); Gregg, *Systems Performance* 2e ch 6.
