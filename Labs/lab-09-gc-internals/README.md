# Lab 09 - Garbage collector internals and tuning

> **Unit** - `rules/09_gc-internals.md` · **Deck** - `Aula/class-09/class-09-gc-internals.pdf`
> **Code** - new console project `Labs/Lab09.Churn/` (add it to `Labs.sln`) · **Model** - CS:APP 9.10; Kokosa 2e ch 7-11

## Goal

Diagnose a GC-bound program with the real tools (counters, traces, GCStats), fix its
allocation pattern, and compare the GC flavours on the same workload.

## Setup

- `Lab09.Churn`: a cache simulator. A `Dictionary<string, CacheEntry>` (class entries with a
  `byte[]` payload of random size 1-64 KB, some above the 85,000-byte LOH threshold) receives a
  steady stream of inserts; entries expire after a fixed number of operations, so most die
  after surviving one or two gen0 GCs ("mid-life crisis"). Run for a fixed number of operations
  and print operations/s and peak working set (`Process.PeakWorkingSet64`).
- Tools: `dotnet tool install -g dotnet-counters`, `dotnet tool install -g dotnet-trace`,
  PerfView (<https://github.com/microsoft/perfview>, Windows).

## Tasks

1. Baseline run with `dotnet-counters monitor -n Lab09.Churn --counters System.Runtime`.
   Record % time in GC, gen0/1/2 GC counts, heap size, allocation rate, LOH size.
2. `dotnet-trace collect --profile gc-verbose -n Lab09.Churn`; open the `.nettrace` in
   PerfView, GCStats view. Report pause times, promoted bytes per gen, the gen2 triggers.
3. Fix, one change at a time, re-measuring after each: rent payloads from
   `ArrayPool<byte>.Shared` and return on eviction; replace `string` keys with `long`; make the
   entry a struct stored in an array-backed table; keep LOH payloads out of the churn (split
   or pool them).
4. Flavours: run the fixed and unfixed versions under Workstation (concurrent on), Server
   (`<ServerGarbageCollector>true</ServerGarbageCollector>`), and Server with DATAS disabled
   (`<GarbageCollectionAdaptationMode>0</GarbageCollectionAdaptationMode>`; DATAS is on by
   default for Server GC since .NET 9). Compare throughput and peak working set.
5. Container limit: run with `DOTNET_GCHeapHardLimit=0x20000000` (512 MB) and report what
   changes.

## Measurable target

- % time in GC below 5% after the fixes.
- Gen2 GC count reduced by >= 50% vs the baseline for the same operation count.
- A Workstation / Server / Server-without-DATAS table with throughput and peak working set.
- Hardware dependency: core count (Server GC uses one heap per core), RAM.

## Deliverable

`REPORT.md` with counters before/after, GCStats excerpts, the flavour table and a one-line
cause for each fix.

## Readings

Kokosa 2e ch 7-12, 15; Richter 4e ch 21; Watson 2e ch 2; Albahari ch 12; MS Learn GC
fundamentals <https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals>
and GC config <https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector>;
Maoni Stephens, *mem-doc* <https://github.com/Maoni0/mem-doc>; BOTR `garbage-collection.md`.
