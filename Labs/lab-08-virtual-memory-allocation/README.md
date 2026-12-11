# Lab 08 - Virtual memory, allocators and allocation-free C#

> **Unit** - `rules/08_virtual-memory-allocation.md` · **Deck** - `Aula/class-08/class-08-virtual-memory-allocation.pdf`
> **Code** - `Labs/Bench/Lab08/` · **Model** - CMU 15-213 L11-14 + malloclab; Harvard CS 61 Malloc pset

## Goal

Rewrite a typical string-heavy parser so that it allocates almost nothing, and measure both
bytes and time.

## Setup

- `Bench/Lab08/LogParseBenchmarks.cs`. Generate 100,000 synthetic log lines in
  `[GlobalSetup]`, e.g. `2026-12-11T10:15:00Z,INFO,svc-42,latency_ms=123`, both as one
  `string` and as UTF-8 `byte[]`.
- The task: total and maximum `latency_ms` per level (INFO/WARN/ERROR). Every variant returns
  the same aggregate; check it in setup.

## Tasks

1. `SplitParse` (baseline): `text.Split('\n')`, `line.Split(',')`, `Substring`,
   `int.Parse(string)`, `Dictionary<string, ...>`.
2. `SpanParse`: walk `ReadOnlySpan<char>` lines; split fields with `MemoryExtensions.Split`
   (returns ranges, .NET 9+) or `IndexOf`; `int.Parse(ReadOnlySpan<char>)`; map the level with
   a `switch` on the span, no key strings.
3. `Utf8Parse`: the same over `ReadOnlySpan<byte>` with `int.TryParse(ReadOnlySpan<byte>, ...)`
   (UTF-8 parsing, .NET 8+) and `"INFO"u8` literals.
4. `PooledLines`: read the text through a reusable buffer rented from `ArrayPool<char>.Shared`
   (as if from a stream), returning it in `finally`.
5. VM side experiment (console, not BenchmarkDotNet): allocate a 1 GB `byte[]` and time the
   first and second pass that writes one byte per 4 KB page; explain the difference with
   demand paging (commit vs first touch, page faults). Repeat with
   `GC.AllocateUninitializedArray<byte>`.

## Measurable target

- `SpanParse` or `Utf8Parse`: >= 90% fewer bytes allocated than `SplitParse` (Alloc Ratio
  <= 0.10) and >= 2x throughput (Ratio <= 0.5).
- Hardware/OS dependency: page size (4 KB, or 2 MB large pages), the OS's zeroing of fresh
  pages; ratio of parse cost to allocation cost depends on the CPU.

## Deliverable

`REPORT.md` with the table (Ratio, Allocated, Alloc Ratio), a short list of every allocation
removed and how, and the first-touch timings.

## Readings

CS:APP 3e 9.1-9.10; Kokosa 2e ch 2, 5, 6, 14; MOS 4e ch 3; Watson 2e ch 2; Alls ch 4;
Albahari ch 12.
