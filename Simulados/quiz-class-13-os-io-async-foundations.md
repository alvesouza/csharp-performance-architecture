---
quiz: "Class 13 — The OS, I/O and Async: foundations"
tags:
  foundations: "Foundations: what async buys and what a system call costs"
  formal-setup: "The models: I/O completion and the async state machine"
  conditions: "When ValueTask pays and when a pipe reader waits correctly"
  assumptions: "Assumptions behind file benchmarks and offloading, and what breaks"
  formal-results: "Stating the allocation rule and the starvation mechanism"
  empirics: "Measuring it: counters, allocations per request, before and after"
---

## foundations

Q: A server handles many concurrent socket reads. According to the course, what does switching from blocking reads to `await`-based reads buy it?
- Each read finishes sooner, because an `await` lets the OS move the request ahead of the synchronous reads in its queue
- The work moves to a background thread, so the calling thread is freed while a pool thread blocks on the device instead
- No system call is made, because the runtime serves awaited reads from a user-space buffer it fills ahead of time
- No thread is held while the device works, so a few threads serve many concurrent operations; one read is not faster
<!-- YW5zOjM= -->
> A blocked thread does no work but still holds stack memory and a kernel object, and thousands of them are costly to keep and schedule. With async, between issuing the read and its completion no thread is blocked on that operation, so a small pool serves many connections. The device and the kernel take as long as before. Moving the blocking to another thread (`Task.Run` around sync I/O) frees nothing.
> Ref: rules/13_os-io-async.md, Key concepts (I/O models); Aula/class-13 deck, "Motivation 1: one thread per connection", "Corollary: threads needed, blocking vs async", "Misconceptions"; Richter 4e ch 28

Q: The course says to batch work per system call, e.g. one 64 KiB read instead of 64 reads of 1 KiB. Which account of a system call's cost justifies that rule?
- A system call costs as much as an ordinary function call, so batching helps only because it reduces the managed allocations
- A system call is cheap in itself; batching only pays because the disk transfers whole blocks and so wastes the partial ones
- Each call pays a mode switch and kernel work directly, and evicts cache and TLB state indirectly; fewer calls pay it less
- Each call starts a context switch to another process, so batching pays because the scheduler runs fewer threads per second
<!-- YW5zOjI= -->
> A system call is a trap: save state, switch privilege, run the handler, return. That direct cost is far above a function call (and side-channel mitigations raised it), and the kernel's code and data also evict your cache lines and TLB entries. The cost is per call, not per byte, so larger reads amortise it; buffered streams and Pipelines exist for that. A system call is not in itself a context switch.
> Ref: rules/13_os-io-async.md, Key concepts (Exceptional control flow; I/O path); Aula/class-13 deck, "Setup 3: user mode, kernel mode, system calls", "Proposition 2: batching reads", "Context switches: direct and indirect cost"; CS:APP 3e ch 8

## formal-setup

Q: In the completion I/O model (Windows IOCP, Linux `io_uring`), the program says "read into this buffer and tell me when done". What constraint follows for that buffer, and why?
- The buffer may be any managed array, since the kernel copies data into it only after the continuation has started
- The buffer must not move until completion, since the OS writes into it meanwhile: it is pinned or comes from the POH
- The buffer must be a `string`, since only immutable managed objects are guaranteed not to be relocated by the GC
- The buffer must be allocated per call, since the OS frees it when the operation completes and it cannot be reused
<!-- YW5zOjE= -->
> In the completion model the kernel fills your buffer while your code runs, so the buffer's address must stay valid until the completion arrives: a compacting GC must not move it, hence pinning or the pinned object heap. In the readiness model (`epoll`, kqueue) the OS only says "ready" and your own non-blocking call then copies the data, so the buffer is not handed over in advance. The buffer stays yours and can be reused.
> Ref: rules/13_os-io-async.md, Key concepts (I/O models); Aula/class-13 deck, "Completion: how IOCP (and io_uring) work", "Consequence: who owns the buffer, and for how long"; MOS 4e ch 5

Q: The C# compiler rewrites an `async` method before it runs. Which description of the code it generates is correct?
- A struct implementing `IAsyncStateMachine`: fields hold the locals live across awaits, and `MoveNext` switches on a state
- A class allocated on every call, whose methods are the pieces of code between awaits and are run by a dedicated new thread
- A struct that blocks the calling thread at each `await` until the awaited task completes, then resumes on that same thread
- A delegate chain built at run time by the JIT, one closure per `await`, that is linked together when the method first runs
<!-- YW5zOjA= -->
> The compiler emits a state-machine struct: locals that survive an `await` become fields, a state number records where to resume, and `MoveNext` is a switch on it. Being a struct is what lets a call whose awaits all complete synchronously run on the caller's stack with no state-machine allocation; only at the first await that must suspend is it moved to the heap with its builder. No thread is created and none is blocked.
> Ref: rules/13_os-io-async.md, Key concepts (The async state machine); Aula/class-13 deck, "The async state machine (1): the source", "The async state machine (2): the generated shape (simplified)"; Richter 4e ch 28

## conditions

Q: A hot method could return `ValueTask<int>` instead of `Task<int>`. Under which condition does the course expect that change to remove allocations?
- When most calls complete synchronously, so the struct holds the result; a method that usually suspends gains nothing
- When most calls suspend on real I/O, since `ValueTask<int>` avoids the state-machine box that `Task<int>` needs on suspension
- When callers await the result several times, since `ValueTask<int>` caches its result so that every later await is free
- When the method is called from many threads at once, since a `ValueTask<int>` may be awaited concurrently without copying
<!-- YW5zOjA= -->
> A `ValueTask<T>` wraps a result directly when the call completes synchronously, which is where it saves the `Task<T>`; when the method suspends, a box is still needed (unless a pooling builder or an `IValueTaskSource` supplies a reusable one), so a method that nearly always suspends gains nothing over `Task`. Awaiting it more than once or concurrently is forbidden, not a benefit.
> Ref: rules/13_os-io-async.md, Key concepts (ValueTask), Common pitfalls; Aula/class-13 deck, "ValueTask<T> in code: no allocation on the synchronous path", "The four ValueTask rules and the bug each prevents"

Q: A `PipeReader` loop parses newline-ended lines; when the last line in the buffer is incomplete it calls `AdvanceTo(buf.Start, buf.Start)`, where `buf.Start` is the start of that partial line. What happens?
- The partial line is discarded, because every byte before the `examined` position counts as consumed and is released
- Nothing goes wrong: the pipe always waits for new data before waking the reader, whatever positions it was given
- The next `ReadAsync` completes at once with the same partial line, since it was not marked examined: the loop spins
- The pipe throws, because `consumed` and `examined` must differ whenever the buffer still holds unparsed bytes
<!-- YW5zOjI= -->
> `AdvanceTo(consumed, examined)` releases data before `consumed` and promises not to wake the reader again for data up to `examined` until more arrives. Here nothing past the partial line's start was marked examined, so the pipe has unexamined data and returns it again immediately: a busy loop. The correct call is `AdvanceTo(buf.Start, buf.End)`: keep the partial line, but mark it seen so the reader waits for new bytes.
> Ref: rules/13_os-io-async.md, Key concepts (Pipelines); Aula/class-13 deck, "AdvanceTo(consumed, examined), precisely", "Pitfalls (4): Pipelines and contexts"

## assumptions

Q: A file-reading benchmark repeats the same read of one file many times and reports the result as disk read speed. Which assumption fails, and what follows?
- That the file is fragmented on disk; defragmenting it first makes the benchmark's number match the device's rated speed
- That `FileStream` buffers nothing; the user-space buffer inflates the result, so it must be set to one byte for disk tests
- That async file I/O is in use; on Linux it runs on pool threads, so the benchmark measures thread hops, not reads
- That each iteration reaches the disk; after the first read the file is in the page cache, so later reads are memory copies
<!-- YW5zOjM= -->
> Reads go through the kernel's page cache: once the file is cached, a read is a copy from memory, orders of magnitude faster than the device. A repeated-read benchmark therefore measures the warm cache unless it controls for it, and its report must say whether the cache was warm. Shrinking the user buffer only adds system calls; it does not reach the disk.
> Ref: rules/13_os-io-async.md, Key concepts (I/O path); Aula/class-13 deck, "Files: the page cache and RandomAccess", "Threats to validity for I/O and async measurements"; CS:APP 3e ch 10

Q: To "make it async", a handler wraps a synchronous file read in `Task.Run(() => SyncIo())` and awaits that. What does this rest on, and why does it fail?
- On the pool running such work on a reserved I/O thread; it fails only on Linux, where the pool has no thread of that kind
- On offloading freeing a thread; it only moves the blocking to a pool thread, which stays blocked while the read runs
- On the JIT turning the synchronous read into an overlapped one; it fails when the file was opened without async flags
- On `Task.Run` reusing the caller's thread; it fails because the read then still runs on the thread that called the handler
<!-- YW5zOjE= -->
> Async scales because no thread waits while the device works. `Task.Run` around a blocking call keeps exactly one thread blocked per operation, now a pool thread instead of the caller's, so under load it consumes the same scarce resource and can feed thread-pool starvation. The fix is a truly asynchronous API (`ReadAsync`, `RandomAccess.ReadAsync`) all the way up.
> Ref: rules/13_os-io-async.md, Common pitfalls; Aula/class-13 deck, "Pitfalls (1): blocking where you should wait"

## formal-results

Q: Consider an `async ValueTask<int>` method compiled with the default builder. Which statement of when one call allocates on the heap is correct and complete?
- It always allocates one state-machine box per call, since the struct must be copied to the heap before the first `await` runs
- If every `await` completes synchronously, nothing is allocated; at the first one that suspends, the state machine is boxed
- It never allocates, since `ValueTask<int>` is a struct and the state machine therefore stays on the caller's stack throughout
- It allocates one box for each `await` that suspends, since each suspension needs a separate continuation object on the heap
<!-- YW5zOjE= -->
> The method runs on the caller's stack until an `await` must suspend; only then is the state machine moved to the heap, with its builder and captured `ExecutionContext`, once per suspended call. If nothing suspends, the result goes into the `ValueTask<int>` struct and no allocation happens (measured: 0 B per call, against about 192 B for a `Task<int>` method that suspends once). `PoolingAsyncValueTaskMethodBuilder` changes the suspended case by reusing boxes from a pool.
> Ref: rules/13_os-io-async.md, Key concepts (The async state machine; ValueTask); Aula/class-13 deck, "Proposition 3: when an async method allocates", "Worked example 5: steps and observed answer"

Q: Under load, request handlers call `.Result` on pending tasks whose continuations must run on thread-pool threads. Which statement of what follows is correct and complete?
- Every request deadlocks at once, even with a single request in flight, because `.Result` always waits for its own thread
- CPU saturates, because each blocked thread spins at full speed while waiting for its task, so adding cores restores latency
- Nothing serious follows, since the pool detects blocked threads at once and creates a new thread for each one immediately
- Blocked threads wait on continuations queued for a free pool thread; injection is slow, so latency explodes at low CPU
<!-- YW5zOjM= -->
> Each `.Result` holds a pool thread until an I/O completes, but the completion's continuation also needs a pool thread. The pool adds threads only gradually (hill climbing, slow injection when all are blocked), so under load the queue grows faster than threads arrive: latency explodes while the CPU sits low, idle cores notwithstanding. With one request and free threads it completes; this is not the `SynchronizationContext` deadlock.
> Ref: rules/13_os-io-async.md, Key concepts (Thread pool and starvation); Aula/class-13 deck, "Thread-pool starvation: the mechanism", "Why the pool cannot rescue itself"; Richter 4e ch 28

## empirics

Q: The lab loads a TCP line-echo server with many connections and wants allocations per request. How does the course measure that number?
- With `[MemoryDiagnoser]` on the server's `Main`, since it reports the bytes allocated by every request the process handles
- From `GC.GetTotalMemory` read once at the end of the run, divided by the number of requests the client generator sent
- From the `dotnet-counters` allocation rate divided by the request rate seen at the client, or from a trace of the run
- From the process working set in Task Manager, divided by the number of open connections at the peak of the load test
<!-- YW5zOjI= -->
> Allocation rate (bytes/s, a `System.Runtime` counter) over request rate (requests/s at the client) gives bytes per request; a trace gives the same with call stacks. `[MemoryDiagnoser]` measures `[Benchmark]` methods, not a running server; `GC.GetTotalMemory` is the current heap size, not the bytes allocated over the run; working set mixes in everything the process maps.
> Ref: rules/13_os-io-async.md, Key concepts (Thread pool and starvation); Aula/class-13 deck, "Empirical side: what to measure, with what", "dotnet-counters: live triage", "Lab brief"

Q: A load generator in which each client waits for the reply before sending its next request reports a good p99 latency while the server is stalling. What explains it, and what does the course prescribe?
- It is closed-loop: stalled clients stop sending, so slow requests go unrecorded; send at a fixed rate, timed from intent
- The p99 is too coarse a statistic for a server; the mean latency over all requests would expose the stall more reliably
- Loopback hides the stall; moving the client to another machine suffices, since a closed loop is exact over a real NIC
- The clients are too few; doubling them keeps the closed loop but removes the bias, as more samples fix any estimator
<!-- YW5zOjA= -->
> A closed-loop client slows down with the server and never measures the requests it would have sent while stuck: coordinated omission, so p99 looks best exactly when the server is worst. An open-loop generator sends at a fixed rate and measures latency from the intended send time. Report p50 and p99 per run over several runs, state client placement (loopback means no NIC), warm up and measure a steady window, and also test a traffic step, where starvation shows.
> Ref: rules/13_os-io-async.md, Key concepts (Thread pool and starvation); Aula/class-13 deck, "Load-testing methodology", "Threats to validity for I/O and async measurements"
