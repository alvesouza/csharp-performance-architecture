---
quiz: "Class 13 — The OS, I/O and Async: concepts"
tags:
  foundations: "Foundations: Little's law, per-event cost and the system call"
  os-io: "Exceptional control flow and the I/O path"
  io-models: "Blocking, readiness and completion I/O"
  async: "Async state machine, ValueTask and contexts"
  pool-pipes: "Thread-pool starvation and Pipelines"
---

## foundations

Q: Requests arrive at rate $\lambda$; each uses $c$ seconds of CPU and waits $w$ seconds for I/O. In steady state, by Little's law $L = \lambda W$, how many threads are held on average when each request blocks a thread throughout, how many are busy with await, and what is the ratio?
- Blocking $\lambda w$, async $\lambda c$, ratio $w/c$, since the CPU time is spent on a thread apart from the request's own
- Blocking $\lambda(c+w)$, async $\lambda c$, ratio $1 + w/c$: the wait drops out of the thread count, the CPU term stays
- Blocking $\lambda(c+w)$, async $\lambda(c+w)/P$ on $P$ cores, ratio $P$, since async spreads each request over all cores
- Blocking $(c+w)/\lambda$, async $c/\lambda$, ratio $1 + w/c$, so the faster requests arrive, the fewer threads are needed
<!-- YW5zOjE= -->
> Apply $L = \lambda W$ to the set of requests currently holding a thread: blocking holds one for $W = c + w$, async only while running, $W = c$, because the wait is an incomplete await. The law needs a stable system; during a traffic step the transient is a separate calculation. In MOS Problem 2.17 (12 ms CPU, a 75 ms disk wait one third of the time) this gives 27 requests/s single-threaded against $83\tfrac13$ with overlap: async raises the ceiling from $1/(c+w)$ to $1/c$ per thread of CPU, never beyond.
> Ref: Aula/class-13 deck, "Theorem: Little's law", "Corollary: threads needed, blocking vs async", "Worked example 2: steps and answer"; rules/13_os-io-async.md, Key concepts (I/O models); MOS 4e ch 2

Q: An event (an interrupt, a system call, a completion) costs $c$ seconds of CPU and occurs $r$ times per second; batching lets one such event handle $k$ of them. What CPU share does it take, and what does batching change?
- A share $r/c$ of one core; batching multiplies that share by $k$, since every batched event does $k$ times the work
- A share $rc$ of one core, so at most $1/c$ events/s per core; batching divides rate and share by $k$, at a latency cost
- A share $rc$ of one core; batching leaves that share unchanged, since every byte is still copied exactly once anyway
- A share $c/r$ of one core; batching divides that share by $k^2$, since both the rate and the cost per event fall by $k$
<!-- YW5zOjE= -->
> In one second, $r$ events of $c$ seconds each keep a core busy $rc$ of the time; $rc \le 1$ gives the ceiling $1/c$. Handling $k$ per event cuts the rate to $r/k$ and the share with it: a NIC at 100,000 packets/s with 5 µs interrupts spends half a core, or about 1.6% with 32 packets per interrupt, at the price of a packet waiting for the batch. The same law explains buffered streams and fewer, larger reads, though the per-byte copy cost does not shrink.
> Ref: Aula/class-13 deck, "Proposition 1: per-event overhead × rate = CPU share", "Proposition 2: batching reads", "Worked example 3: steps, answer, interpretation"; rules/13_os-io-async.md, Key concepts (Exceptional control flow; I/O path); MOS 4e ch 5

Q: In the CS:APP classification of exceptions, what kind of exception is a system call?
- An interrupt, raised asynchronously by a device when the requested data is ready
- A fault, raised when the program touches a kernel page and then retried by the OS
- A trap, an intentional transfer to the kernel that returns to the next instruction
- An abort, raised by the hardware when user code tries to run a privileged instruction
<!-- YW5zOjI= -->
> A system call is a trap: the program deliberately enters kernel mode, the handler runs, and control returns to the next instruction. Interrupts come asynchronously from devices, faults such as page faults are recoverable errors that may re-execute the instruction, and aborts are unrecoverable. Because it is a trap, a system call is not a slow function call: the mode switch, the kernel's work and the cache/TLB disturbance all count, so work is batched per call.
> Ref: Aula/class-13 deck, "Setup 2: exceptions — four ways to enter the kernel", "Setup 3: user mode, kernel mode, system calls"; rules/13_os-io-async.md, Key concepts (Exceptional control flow); CS:APP 3e §8.1.2

## os-io

Q: A program calls stream.Read(buffer) once and assumes the buffer is now full. What is wrong?
- A read may return fewer bytes than asked, so it must loop or use ReadExactly or ReadAtLeast
- A read always fills the buffer, but only after a second call flushes the kernel's page cache
- A read returns zero bytes until the device finishes a whole block, so the call must be retried
- A read fills the buffer but in reverse order, so the bytes must be reversed before parsing them
<!-- YW5zOjA= -->
> Short counts are normal: a read returns what is available, which can be less than the buffer size. Loop until you have what you need, or use ReadExactly/ReadAtLeast. A return value of zero means end of stream, not "try again later".
> Ref: Aula/class-13 deck, "Setup 5: Unix I/O — descriptors and short counts", "Worked example 7: the buffer, packet by packet", "Pitfalls (3): bytes, buffers and files"; rules/13_os-io-async.md, Key concepts (I/O path); CS:APP 3e §10.4–10.5

## io-models

Q: What is the difference between the readiness model of epoll and the completion model of IOCP?
- Epoll performs the read into your buffer and signals when done; IOCP only reports readiness
- Epoll blocks one thread per socket; IOCP spins a thread per core waiting on every socket
- Epoll works only for files and IOCP only for sockets, so .NET needs both on every system
- Epoll reports that a socket is readable so you then read; IOCP does the read and reports done
<!-- YW5zOjM= -->
> Readiness (epoll, kqueue) says "the socket is readable now", after which the program issues a non-blocking read. Completion (IOCP, io_uring) is handed the buffer, performs the operation and reports when it is done. The swapped version is the common slip; neither model needs a blocked thread per socket. Under completion I/O the OS owns the buffer until the operation finishes, which is why .NET pins it for that interval.
> Ref: Aula/class-13 deck, "Setup 8: four I/O models", "Readiness: how epoll works", "Completion: how IOCP (and io_uring) work"; rules/13_os-io-async.md, Key concepts (I/O models); Richter 4e ch 28

Q: On Linux, how does .NET carry out an asynchronous file read, compared with a socket read?
- Files mostly use blocking calls on thread-pool threads, while sockets use an epoll engine
- Files use io_uring completion queues, while sockets use blocking calls on dedicated threads
- Files and sockets both go through IOCP emulation, which the runtime ports to Linux
- Files and sockets both use epoll readiness, which reports a file readable once cached
<!-- YW5zOjA= -->
> .NET uses IOCP on Windows and an epoll-based socket engine on Linux; asynchronous file I/O on Linux is largely performed by blocking calls on thread-pool threads. Async lets few threads serve many concurrent operations; it does not make any single operation faster. Regular files are always "ready", so readiness cannot help them; a file benchmark therefore measures different machinery on each OS, and lab reports must state the OS.
> Ref: Aula/class-13 deck, "What .NET uses on each OS", "Misconceptions"; rules/13_os-io-async.md, Key concepts (I/O models); Richter 4e ch 28

## async

Q: When does a C# async method allocate its state machine on the heap?
- At the first line of the method, since the state machine is a class allocated on every call
- At every await, since each await allocates a new continuation object for the scheduler
- At the first await that is not yet complete, boxing the machine with its builder and context
- At the return statement, since the result Task must be allocated before the caller resumes
<!-- YW5zOjI= -->
> The compiler generates a struct state machine. If every await completes synchronously the method runs to the end on the caller's stack with no state-machine allocation, though a completed Task<T> may still be allocated unless cached. At the first incomplete await the struct is boxed to the heap together with its builder and captured ExecutionContext, and later suspensions of the same call reuse that box. Measured on .NET 10.0.1: a synchronously completing ValueTask<int> 0 B per call, Task<int> with a cached result 0 B, uncached 72 B, one suspension about 192 B.
> Ref: Aula/class-13 deck, "Proposition 3: when an async method allocates", "Worked example 5: steps and observed answer"; rules/13_os-io-async.md, Key concepts (The async state machine); Richter 4e ch 28

Q: A method returns a ValueTask<int>, and a caller stores it in a field and awaits it in two places. Why is this a bug?
- A ValueTask holds its result in a static slot, so the second await reads another caller's value
- A ValueTask is a class with a finalizer, so storing it in a field delays its collection by a GC
- A ValueTask cannot be stored in a field, since it is a ref struct that lives only on the stack
- A ValueTask may wrap a reusable source, so awaiting it twice can observe a later operation
<!-- YW5zOjM= -->
> A ValueTask may wrap an IValueTaskSource that the producer reuses for the next operation once the first await consumes the result. Rules: await it once, never concurrently, no .Result before completion; call .AsTask() if you need any of those. It is an ordinary struct, not a ref struct, which is why it can be stored and misused.
> Ref: Aula/class-13 deck, "The four ValueTask rules and the bug each prevents", "Worked example 8: answers"; rules/13_os-io-async.md, Key concepts (ValueTask / ValueTask<T>); Richter 4e ch 28

## pool-pipes

Q: Request handlers call .Result on pending tasks, and under load latency explodes while CPU stays low. Which dotnet-counters pattern fits this thread-pool starvation?
- GC heap size climbing, % time in GC high, and gen2 counts rising with every request
- Allocation rate near zero, thread count falling, and exceptions per second climbing
- Thread-pool queue length climbing, thread count growing steadily, and low CPU usage
- Lock contention count high, CPU pegged at 100%, and the queue length staying near zero
<!-- YW5zOjI= -->
> Sync-over-async blocks a pool thread while the continuation that would unblock it waits in the queue for a free thread. The pool injects threads only slowly, so the queue grows, the thread count creeps up, and CPU stays low because the threads are blocked, not working. High CPU with a calm pool is CPU saturation, a case for a CPU profile instead, and high GC time is a different disease. The fix is to await instead of blocking; more minimum threads only hide the symptom.
> Ref: Aula/class-13 deck, "Thread-pool starvation: the mechanism", "Worked example 6: (c) reading the counters, (d) the fix", "dotnet-counters: live triage"; rules/13_os-io-async.md, Key concepts (Thread pool and starvation); Richter 4e ch 28

Q: A PipeReader loop parses newline-ended messages and always calls AdvanceTo(buffer.End). The last line in the buffer is often incomplete. What happens?
- The partial message is marked consumed and released, so its first part is lost
- The partial message is kept, but the reader never wakes again for more data
- The partial message is copied to a new segment, so each call allocates a buffer
- The partial message is parsed as complete, since End marks a message boundary
<!-- YW5zOjA= -->
> Data before consumed is released. Passing buffer.End as consumed throws away the incomplete tail; the fix is consumed at the end of the last complete message and examined at buffer.End, so the reader wakes only when more data arrives. Waiting for more data after examining everything is intended behaviour, not a stall. In the deck's replay of "alpha\nbe", "ta\ngam", "ma\n", the correct loop yields alpha, beta, gamma and the buggy one alpha, ta, ma.
> Ref: Aula/class-13 deck, "AdvanceTo(consumed, examined), precisely", "Worked example 7: the buffer, packet by packet", "Pitfalls (4): Pipelines and contexts"; rules/13_os-io-async.md, Key concepts (Pipelines); MS Learn System.IO.Pipelines
