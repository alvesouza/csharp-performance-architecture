---
quiz: "Class 13 — The OS, I/O and Async: concepts"
tags:
  os-io: "Exceptional control flow and the I/O path"
  io-models: "Blocking, readiness and completion I/O"
  async: "Async state machine, ValueTask and contexts"
  pool-pipes: "Thread-pool starvation and Pipelines"
---

## os-io

Q: In the CS:APP classification of exceptions, what kind of exception is a system call?
- An interrupt, raised asynchronously by a device when the requested data is ready
- A fault, raised when the program touches a kernel page and then retried by the OS
- A trap, an intentional transfer to the kernel that returns to the next instruction
- An abort, raised by the hardware when user code tries to run a privileged instruction
<!-- YW5zOjI= -->
> A system call is a trap: the program deliberately enters kernel mode, the handler runs, and control returns to the next instruction. Interrupts come asynchronously from devices, faults such as page faults are recoverable errors that may re-execute the instruction, and aborts are unrecoverable.
> Ref: rules/13_os-io-async.md, Key concepts (Exceptional control flow); CS:APP 3e ch 8 Exceptional Control Flow

Q: Why does a context switch cost more than saving and restoring the registers?
- The kernel must copy the old thread's whole stack to disk before the next one may run
- The next thread starts with caches, branch predictors and TLB warmed for the old thread
- The CPU must flush every cache level to DRAM so the next thread sees coherent memory
- The scheduler must recompile the next thread's hot methods, since its code was evicted
<!-- YW5zOjE= -->
> Beyond the register save and stack switch (plus an address-space switch between processes), the incoming thread finds caches, branch predictors and the TLB filled with the previous thread's state and pays misses until they warm up again. Stacks are not written to disk, and coherence makes a full cache flush unnecessary.
> Ref: rules/13_os-io-async.md, Key concepts (Exceptional control flow); CS:APP 3e ch 8 Exceptional Control Flow

Q: A program calls stream.Read(buffer) once and assumes the buffer is now full. What is wrong?
- A read may return fewer bytes than asked, so it must loop or use ReadExactly or ReadAtLeast
- A read always fills the buffer, but only after a second call flushes the kernel's page cache
- A read returns zero bytes until the device finishes a whole block, so the call must be retried
- A read fills the buffer but in reverse order, so the bytes must be reversed before parsing them
<!-- YW5zOjA= -->
> Short counts are normal: a read returns what is available, which can be less than the buffer size. Loop until you have what you need, or use ReadExactly/ReadAtLeast. A return value of zero means end of stream, not "try again later".
> Ref: rules/13_os-io-async.md, Key concepts (I/O path) and Common pitfalls; CS:APP 3e ch 10 System-Level I/O

## io-models

Q: What is the difference between the readiness model of epoll and the completion model of IOCP?
- Epoll performs the read into your buffer and signals when done; IOCP only reports readiness
- Epoll blocks one thread per socket; IOCP spins a thread per core waiting on every socket
- Epoll works only for files and IOCP only for sockets, so .NET needs both on every system
- Epoll reports that a socket is readable so you then read; IOCP does the read and reports done
<!-- YW5zOjM= -->
> Readiness (epoll, kqueue) says "the socket is readable now", after which the program issues a non-blocking read. Completion (IOCP, io_uring) is handed the buffer, performs the operation and reports when it is done. The swapped version is the common slip; neither model needs a blocked thread per socket.
> Ref: rules/13_os-io-async.md, Key concepts (I/O models); Richter 4e ch 28 I/O-Bound Asynchronous Operations

Q: On Linux, how does .NET carry out an asynchronous file read, compared with a socket read?
- Files mostly use blocking calls on thread-pool threads, while sockets use an epoll engine
- Files use io_uring completion queues, while sockets use blocking calls on dedicated threads
- Files and sockets both go through IOCP emulation, which the runtime ports to Linux
- Files and sockets both use epoll readiness, which reports a file readable once cached
<!-- YW5zOjA= -->
> .NET uses IOCP on Windows and an epoll-based socket engine on Linux; asynchronous file I/O on Linux is largely performed by blocking calls on thread-pool threads. Async lets few threads serve many concurrent operations; it does not make any single operation faster.
> Ref: rules/13_os-io-async.md, Key concepts (I/O models); Richter 4e ch 28 I/O-Bound Asynchronous Operations

## async

Q: When does a C# async method allocate its state machine on the heap?
- At the first line of the method, since the state machine is a class allocated on every call
- At every await, since each await allocates a new continuation object for the scheduler
- At the first await that is not yet complete, boxing the machine with its builder and context
- At the return statement, since the result Task must be allocated before the caller resumes
<!-- YW5zOjI= -->
> The compiler generates a struct state machine. If every await completes synchronously the method runs to the end on the caller's stack with no state-machine allocation, though a completed Task<T> may still be allocated unless cached. At the first incomplete await the struct is boxed to the heap together with its builder and captured ExecutionContext.
> Ref: rules/13_os-io-async.md, Key concepts (The async state machine); Richter 4e ch 28 I/O-Bound Asynchronous Operations

Q: A method returns a ValueTask<int>, and a caller stores it in a field and awaits it in two places. Why is this a bug?
- A ValueTask holds its result in a static slot, so the second await reads another caller's value
- A ValueTask is a class with a finalizer, so storing it in a field delays its collection by a GC
- A ValueTask cannot be stored in a field, since it is a ref struct that lives only on the stack
- A ValueTask may wrap a reusable source, so awaiting it twice can observe a later operation
<!-- YW5zOjM= -->
> A ValueTask may wrap an IValueTaskSource that the producer reuses for the next operation once the first await consumes the result. Rules: await it once, never concurrently, no .Result before completion; call .AsTask() if you need any of those. It is an ordinary struct, not a ref struct, which is why it can be stored and misused.
> Ref: rules/13_os-io-async.md, Key concepts (ValueTask) and Common pitfalls; Richter 4e ch 28 I/O-Bound Asynchronous Operations

Q: What does ConfigureAwait(false) change about an await in library code?
- It makes the awaited operation complete synchronously, so no continuation is queued
- It resumes on any pool thread instead of posting back to the captured context
- It disables the ExecutionContext flow, so the continuation loses its async locals
- It raises the continuation's priority, so it runs before other queued work items
<!-- YW5zOjE= -->
> By default await captures the current SynchronizationContext or TaskScheduler and resumes on it; ConfigureAwait(false) lets the continuation run on any pool thread, which avoids a post and the classic UI or legacy ASP.NET deadlock. ASP.NET Core has no SynchronizationContext, so there it does not change throughput.
> Ref: rules/13_os-io-async.md, Key concepts (Contexts) and Common pitfalls; Richter 4e ch 28 I/O-Bound Asynchronous Operations

## pool-pipes

Q: Request handlers call .Result on pending tasks, and under load latency explodes while CPU stays low. Which dotnet-counters pattern fits this thread-pool starvation?
- GC heap size climbing, % time in GC high, and gen2 counts rising with every request
- Allocation rate near zero, thread count falling, and exceptions per second climbing
- Thread-pool queue length climbing, thread count growing steadily, and low CPU usage
- Lock contention count high, CPU pegged at 100%, and the queue length staying near zero
<!-- YW5zOjI= -->
> Sync-over-async blocks a pool thread while the continuation that would unblock it waits in the queue for a free thread. The pool injects threads only slowly, so the queue grows, the thread count creeps up, and CPU stays low because the threads are blocked, not working. High GC time is a different disease.
> Ref: rules/13_os-io-async.md, Key concepts (Thread pool and starvation) and Common pitfalls; Richter 4e ch 28 I/O-Bound Asynchronous Operations

Q: A PipeReader loop parses newline-ended messages and always calls AdvanceTo(buffer.End). The last line in the buffer is often incomplete. What happens?
- The partial message is marked consumed and released, so its first part is lost
- The partial message is kept, but the reader never wakes again for more data
- The partial message is copied to a new segment, so each call allocates a buffer
- The partial message is parsed as complete, since End marks a message boundary
<!-- YW5zOjA= -->
> Data before consumed is released. Passing buffer.End as consumed throws away the incomplete tail; the fix is consumed at the end of the last complete message and examined at buffer.End, so the reader wakes only when more data arrives. Waiting for more data after examining everything is intended behaviour, not a stall.
> Ref: rules/13_os-io-async.md, Key concepts (Pipelines) and Common pitfalls; MS Learn *System.IO.Pipelines*
