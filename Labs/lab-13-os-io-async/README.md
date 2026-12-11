# Lab 13 - The OS, I/O and async

> **Unit** - `rules/13_os-io-async.md` · **Deck** - `Aula/class-13/class-13-os-io-async.pdf`
> **Code** - new projects `Labs/Lab13.EchoServer/` and `Labs/Lab13.LoadGen/` (add to `Labs.sln`) · **Model** - CMU 15-213 L16-20; Cornell CS 3410 wk 10-11

## Goal

Build the same TCP line-echo server twice, once with the classic blocking style hidden behind
async, once with `System.IO.Pipelines`, and see thread-pool starvation and allocation rates in
live counters.

## Setup

- `Lab13.EchoServer`: `TcpListener` (or `Socket`) on localhost; a command-line switch selects
  the implementation. Each connection echoes every `\n`-terminated line.
- `Lab13.LoadGen`: $C$ concurrent clients (e.g. 100, 500, 1,000), each sending lines for a fixed
  duration and counting echoed lines; prints requests/s and latency percentiles (p50, p99).
- `dotnet-counters monitor -n Lab13.EchoServer --counters System.Runtime` during each run.

## Tasks

1. `v1` (baseline): per connection, `StreamReader.ReadLine()` / `StreamWriter.WriteLine()` on
   the `NetworkStream`, run with `Task.Run` and blocked on with `.Result`/`.Wait()`
   (sync-over-async). Watch the thread-pool thread count climb and the queue length grow
   (counter `threadpool-queue-length`; in the .NET 9+ `System.Runtime` meter,
   `dotnet.thread_pool.queue.length`).
2. `v2`: `PipeReader`/`PipeWriter` over the socket (`PipeReader.Create(stream)` or
   `SocketConnection`-style), parse lines with `SequenceReader<byte>` (`TryReadTo(..., (byte)'\n')`),
   write back without allocating strings, fully `async` with `ValueTask` where the BCL offers it.
3. Measure allocations per request: allocation rate (bytes/s) from counters divided by
   requests/s, for both versions and each $C$.
4. Use `ConfigureAwait(false)` where it matters and explain why it does nothing in a console
   app without a `SynchronizationContext`.
5. Explain, with CS:APP ch 10 and MOS ch 5, what the OS does per `recv`/`send`, and how the
   runtime's I/O completion ports (Windows) or epoll (Linux) let few threads serve many sockets.
6. Optional (.NET 11 SDK): note the state of runtime async from Toub's .NET 11 post; it is still
   evolving, so do not base the target on it.

## Measurable target

- `v2`: no thread-pool starvation; the queue-length counter stays near 0 at the highest $C$.
- `v2` >= 2x the requests/s of `v1` at the highest $C$.
- Allocations per request reduced by >= 80% in `v2`.
- Hardware/OS dependency: core count (thread-pool sizing), OS network stack; loopback hides
  real network latency, so state that the result is CPU/runtime-bound.

## Deliverable

`REPORT.md` with the requests/s, p99 latency, allocations/request table per $C$, counter
screenshots or logs, and the OS explanation.

## Readings

CS:APP 3e ch 8, 10; Richter 4e ch 28; MOS 4e ch 2, 5, 11; Stallings 8e ch 7-8; Watson 2e ch 4;
Wagner items 27-34; Alls ch 8-9, 16; Albahari ch 14-16.
