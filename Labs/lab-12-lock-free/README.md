# Lab 12 - Lock-free synchronization and concurrent data structures

> **Unit** - `rules/12_lock-free.md` · **Deck** - `Aula/class-12/class-12-lock-free.pdf`
> **Code** - `Labs/Bench/Lab12/` · **Model** - MIT 6.172 L16-17 (Synchronization Without Locks); Cornell CS 3410 Concurrent Hash Table

## Goal

Build a single-producer single-consumer (SPSC) ring buffer that is correct under the .NET
memory model, prove it with a stress test, and compare it with the BCL's concurrent queues.

## Setup

- `Bench/Lab12/SpscRing.cs`: capacity a power of two, `long head` and `long tail` on separate
  cache lines (`PaddedLong`: 128 B, value at offset 64, see `rules/11`), a producer-side cached copy of `head` and a consumer-side cached copy
  of `tail`, `Volatile.Read`/`Volatile.Write` for the indices (release on publish, acquire on
  observe). `TryEnqueue`/`TryDequeue` never allocate.
- `Bench/Lab12/QueueBenchmarks.cs`: one producer thread, one consumer thread, $10^7$ items of
  type `long` per invocation.

## Tasks

1. `ConcurrentQueueSpsc` (baseline): `ConcurrentQueue<long>`, consumer spins with
   `TryDequeue` and `SpinWait.SpinOnce(sleep1Threshold: -1)`. Use the same never-sleeping wait
   in every variant: plain `SpinOnce()` reaches `Thread.Sleep(1)` and producer and consumer fall
   into a one-lap-per-sleep lockstep (deck 12, Empirical side 2: about 200x slower).
2. `ChannelBounded`: `Channel.CreateBounded<long>(new BoundedChannelOptions(capacity)
   { SingleReader = true, SingleWriter = true })`, synchronous `TryWrite`/`TryRead` loops
   with spin, then the `async` `WriteAsync`/`ReadAsync` version.
3. `SpscRingBench`: your ring with the same spin policy, in two versions: padded indices only,
   and padded indices plus the cached copy of the other side's index.
4. Stress test (console, not timed): $10^8$ items, producer writes $0, 1, 2, \dots$, consumer
   asserts each value equals the expected next sequence number; any gap, duplicate or
   reordering fails. Run it at least 10 times, and once with the `Volatile` calls replaced by
   plain accesses to see whether it still passes on your CPU (and why that proves nothing).
5. A Treiber stack with `Interlocked.CompareExchange`: write it, explain why the GC removes the
   classic ABA problem for reference nodes, and when ABA returns (pooled nodes, indices).
6. Ring capacity sweep (64 to 65,536): explain the effect with cache residency and with how
   often producer and consumer touch the same line.

## Measurable target

- Throughput of both ring versions measured against `ConcurrentQueueSpsc` (Ratio column, with
  its error), each result explained in `REPORT.md` by which cache lines producer and consumer
  read and write per item. There is no fixed speed-up to reach: on the course's i7-9750H
  (deck 12, Motivation 3) the cached-index ring was only about 7% faster than `ConcurrentQueue<long>`
  (435 vs 468 ms for $2\times10^7$ items) and the padded ring without caching about 2x slower
  (974 ms). Report both ratios on your CPU and, for each version, whether it beats
  `ConcurrentQueue` and why; a ring that loses with a correct explanation meets the target.
- 0 B allocated per operation for the ring (MemoryDiagnoser `Allocated` is 0 apart from setup).
- The $10^8$-operation stress test passes every run.
- Hardware dependency: core-to-core latency (same CCX/cluster vs not; pin threads if you can),
  SMT siblings.

## Deliverable

`REPORT.md` with the table, the stress-test log, the Treiber stack and the ABA note, and the
capacity sweep.

## Readings

CS:APP 3e 12.5, 12.7; Richter 4e ch 29-30; Albahari ch 22; Herlihy & Shavit, *The Art of
Multiprocessor Programming* 2e ch 3, 5, 7, 10 (on disk); Toub, *Performance Improvements in .NET 10*
(threading sections).
