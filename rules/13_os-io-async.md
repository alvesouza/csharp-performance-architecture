# Unit 13 - The OS, I/O and async

> **Class** - 13 (deck: Aula/class-13/class-13-os-io-async.pdf; lab: Labs/lab-13-os-io-async/)
> **Main book** - CS:APP 3e ch 8 Exceptional Control Flow, ch 10 System-Level I/O; Richter 4e ch 28 I/O-Bound Asynchronous Operations
> **Other refs** - MOS 4e ch 2 Processes and Threads, ch 5 Input/Output, ch 11 Case Study 2: Windows 8; Stallings 8e ch 7 Input/Output, ch 8 Operating System Support; Watson 2e ch 4 Asynchronous Programming; Wagner 2e items 27-34; Alls ch 8 File and Stream I/O, ch 9 Enhancing the Performance of Networked Applications, ch 16 Asynchronous Programming; Albahari ch 14 Concurrency & Asynchrony, ch 15 Streams and I/O, ch 16 Networking; Duffy, *Concurrent Programming on Windows* (2009) Ch. 7 (Thread Pools), Ch. 8 (Asynchronous Programming Models), Ch. 15 (Input and Output); Gregg, *Systems Performance* 2e (2021) Ch. 3 (Operating Systems), Ch. 8 (File Systems), Ch. 9 (Disks), Ch. 10 (Network); MS Learn *System.IO.Pipelines* <https://learn.microsoft.com/en-us/dotnet/standard/io/pipelines>; MS Learn *dotnet-counters* <https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-counters>; BOTR `runtime-async-codegen.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>; Toub, *Performance Improvements in .NET 11* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/> (Runtime Async)
> **Model course** - CMU 15-213 L16-20 (Processes; Exceptional Control Flow; System-Level I/O; Network Programming I-II); Cornell CS 3410 wk 10-11 (Processes; System calls 1-2); Harvard CS 61 WeensyOS, Process control, Shell psets

---

## Learning goals

- Explain what a system call, an interrupt and a context switch cost, and why blocking a thread on I/O wastes a scarce resource.
- Compare the readiness (epoll) and completion (IOCP, io_uring) I/O models and map them to what .NET does on each OS.
- Describe the compiler's async state machine, when it allocates, and what `ValueTask`, `IValueTaskSource` and pooling builders remove.
- Detect thread-pool starvation (sync-over-async) with `dotnet-counters` and fix it.
- Write streaming parsers with `System.IO.Pipelines` and positioned file I/O with `RandomAccess`.

## Key concepts

**Exceptional control flow (CS:APP ch 8).** *Exceptions* transfer control to the kernel: interrupts (asynchronous, from devices), traps (intentional: **system calls**), faults (page faults, recoverable), aborts. A system call switches to kernel mode, runs the handler, and returns; it costs far more than a function call, and side-channel mitigations raised that cost further. A **context switch** saves one thread's registers, switches stacks (and address spaces between processes), and leaves caches, branch predictors and TLB warm for the wrong thread. A process is an address space + threads (MOS ch 2); the scheduler time-slices runnable threads over cores.

**I/O path (CS:APP ch 10; MOS ch 5).** `read`/`write` copy between user buffers and the kernel's **page cache**; the device works in blocks, the kernel reads ahead on sequential access. Small unbuffered reads pay one syscall each: buffer in user space (CS:APP's RIO package, .NET's `FileStream`/`BufferedStream`), and read in large chunks. Short counts are normal and must be looped on.

**I/O models.** *Blocking*: a thread per in-flight operation. *Readiness* (`epoll`, kqueue): "tell me when the socket is readable", then do a non-blocking read. *Completion* (Windows **IOCP**, Linux `io_uring`): "do this read into this buffer and tell me when done". .NET uses IOCP on Windows and an epoll-based socket engine on Linux; asynchronous *file* I/O on Linux is largely performed by blocking calls on thread-pool threads. Async does not make one operation faster; it lets few threads serve many concurrent operations.

**The async state machine (Richter ch 28; Watson ch 4).** The compiler turns an `async` method into a struct implementing `IAsyncStateMachine`. If every `await` completes synchronously, the method runs to the end on the caller's stack with no state-machine allocation (a completed `Task<T>` may still be allocated unless cached). At the **first incomplete await**, the state machine is boxed to the heap together with its builder and captured `ExecutionContext`; the continuation is queued when the awaited operation completes. Cost per suspended call: at least one allocation plus scheduling.

**`ValueTask` / `ValueTask<T>`.** A struct that wraps either a result (synchronous completion, no allocation), a `Task`, or an `IValueTaskSource`. Rules: await it **once**; never await it concurrently; never call `.Result`/`GetAwaiter().GetResult()` before it completes; call `.AsTask()` if you need any of those. `IValueTaskSource<T>` with `ManualResetValueTaskSourceCore<T>` lets one reusable object back every operation of a connection (sockets do this). `[AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder<>))]` pools the boxes of a hot `async ValueTask` method.

**Contexts.** `await` captures the current `SynchronizationContext`/`TaskScheduler` and resumes on it; `ConfigureAwait(false)` resumes on any pool thread, avoiding a post (and the classic UI/legacy ASP.NET deadlock). Use it in library code; ASP.NET Core has no `SynchronizationContext`.

**Thread pool and starvation.** Work items run on a pool of worker threads; the pool adds threads with a hill-climbing heuristic and injects new ones only slowly when all are blocked. **Sync-over-async** (`.Result`, `.Wait()`, `GetAwaiter().GetResult()` on a pending task) blocks a pool thread while the continuation that would unblock it waits in the queue for a free thread: under load, latency explodes. Symptoms in `dotnet-counters monitor --counters System.Runtime`: ThreadPool queue length climbing, thread count growing steadily, low CPU.

**Pipelines.** `PipeReader`/`PipeWriter` manage pooled buffers for you. `ReadAsync` returns a `ReadOnlySequence<byte>` (possibly multi-segment); you parse what is complete and call `AdvanceTo(consumed, examined)`: data before `consumed` is released, data up to `examined` will not wake you again until more arrives. No per-message allocation, natural backpressure.

**Runtime async (.NET 11, evolving).** In .NET 11 the runtime itself can implement async methods instead of the compiler-generated state machine, aiming to cut allocation and overhead of suspended calls (Toub's .NET 11 post; BOTR `runtime-async-codegen.md`). Treat details and defaults as subject to change; measure on your target runtime.

## Common pitfalls

- `.Result` / `.Wait()` inside request handlers or `Parallel.For` bodies (starvation), or `Task.Run(() => SyncIo())` to "make it async" (just moves the blocking).
- `async void` outside event handlers: exceptions crash the process, callers cannot await.
- Awaiting a `ValueTask` twice or storing it in a field for later; returning `ValueTask` from methods that almost always suspend (no gain over `Task`).
- Reading a `StreamReader.ReadLineAsync` loop per byte-sized message and allocating a `string` per line in a server hot path.
- Ignoring short reads: `stream.Read(buffer)` may return fewer bytes than asked (use `ReadExactly`/`ReadAtLeast`).
- Calling `PipeReader.AdvanceTo(buffer.End)` when the last line is incomplete: the partial message is lost.
- `FileStream` with tiny buffers and per-byte calls; or `File.ReadAllText` on multi-GB files.
- Forgetting `ConfigureAwait(false)` in libraries used by UI apps; adding it in ASP.NET Core and believing it changes throughput there.

## Code patterns

Line echo with Pipelines (no per-line allocation):

```csharp
using System.Buffers;
using System.IO.Pipelines;
using System.Net.Sockets;

static async Task EchoLinesAsync(Socket socket)
{
    await using var stream = new NetworkStream(socket, ownsSocket: true);
    PipeReader reader = PipeReader.Create(stream);
    PipeWriter writer = PipeWriter.Create(stream);
    while (true)
    {
        ReadResult result = await reader.ReadAsync();
        ReadOnlySequence<byte> buffer = result.Buffer;
        while (TryReadLine(ref buffer, out ReadOnlySequence<byte> line))
        {
            foreach (ReadOnlyMemory<byte> segment in line) writer.Write(segment.Span);
            writer.Write("\n"u8);
        }
        await writer.FlushAsync();
        reader.AdvanceTo(buffer.Start, buffer.End);   // keep the partial line, wait for more bytes
        if (result.IsCompleted) break;
    }
    await reader.CompleteAsync();
    await writer.CompleteAsync();
}

static bool TryReadLine(ref ReadOnlySequence<byte> buffer, out ReadOnlySequence<byte> line)
{
    SequencePosition? newline = buffer.PositionOf((byte)'\n');
    if (newline is null) { line = default; return false; }
    line = buffer.Slice(0, newline.Value);
    buffer = buffer.Slice(buffer.GetPosition(1, newline.Value));
    return true;
}
```

`ValueTask` fast path + pooled slow path:

```csharp
using System.Runtime.CompilerServices;

public ValueTask<int> ReadAsync(Memory<byte> destination, CancellationToken ct = default)
{
    if (_buffered.Length > 0)                                   // common case: no await, no allocation
    {
        int n = Math.Min(_buffered.Length, destination.Length);
        _buffered.Span[..n].CopyTo(destination.Span);
        _buffered = _buffered[n..];
        return new ValueTask<int>(n);
    }
    return FillAndReadAsync(destination, ct);
}

[AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder<>))]
private async ValueTask<int> FillAndReadAsync(Memory<byte> destination, CancellationToken ct)
{
    int read = await _inner.ReadAsync(_storage, ct).ConfigureAwait(false);
    _buffered = _storage[..read];
    return await ReadAsync(destination, ct).ConfigureAwait(false);
}
```

Sync-over-async and its fix:

```csharp
// Starves the pool under load: a pool thread blocks waiting for a continuation that needs a pool thread.
string body = http.GetStringAsync(url).Result;

// Fix: async all the way up.
string body2 = await http.GetStringAsync(url).ConfigureAwait(false);
```

Positioned, handle-based file reads (no shared `Position`, no `FileStream` buffering):

```csharp
using Microsoft.Win32.SafeHandles;

using SafeFileHandle handle = File.OpenHandle(path, FileMode.Open, FileAccess.Read,
                                              FileShare.Read, FileOptions.Asynchronous);
byte[] block = new byte[64 * 1024];
int read = await RandomAccess.ReadAsync(handle, block, fileOffset: 1L << 20);
```

## Self-check questions

1. Classify interrupt, trap, fault and abort, and give a .NET-visible example of each.
2. Why does a context switch cost more than the register save/restore itself?
3. Contrast epoll and IOCP. What does .NET do on Linux for sockets, and for files?
4. When does an `async` method allocate, and what exactly is allocated at the first incomplete `await`?
5. State the four usage rules of `ValueTask` and the bug each one prevents.
6. Explain, step by step, how `.Result` in a request handler leads to thread-pool starvation, and which counters show it.
7. In `PipeReader.AdvanceTo(consumed, examined)`, what happens if you set `examined` too early, and if you set `consumed` too late?
8. What does .NET 11 runtime async change compared to the compiler state machine, and why should lab results state the runtime version?
