---
quiz: "Class 12 — Lock-free Synchronization and Concurrent Data Structures: foundations"
tags:
  foundations: "Foundations: why go lock-free and what progress it promises"
  formal-setup: "The models: CAS semantics and the SPSC ring state"
  conditions: "When a no-CAS ring or an ABA-free stack is correct"
  assumptions: "Assumptions behind spinning and the cached-index ring"
  formal-results: "Stating linearizability and the publication guarantee"
  empirics: "Measuring it: stress tests and what passing on x86 proves"
---

## foundations

Q: A team wants to replace a `lock` around a shared structure with a lock-free design. Which justification for doing so does the course accept?
- Lock-free code is always faster than a lock, since it never enters the kernel and never makes one thread wait for another
- A stalled thread must not stall the others, or a measured lock is the bottleneck; lock-free is a progress property
- Lock-free code needs no memory ordering, since every CAS is atomic and so plain reads around it see the latest values
- Lock-free code guarantees that every thread finishes each operation in a bounded number of steps, whatever the load
<!-- YW5zOjE= -->
> A lock holder that is preempted or page-faults blocks every waiter; lock-free removes that, because some thread always makes progress. It does not promise speed: uncontended, a `lock` is a few atomics, and contended CAS loops serialize on one line and waste failed attempts. Bounded steps for every thread is wait-freedom, a stronger property, and lock-free code still needs acquire/release around its plain accesses.
> Ref: rules/12_lock-free.md, Key concepts (Progress guarantees; Contention), Common pitfalls; Aula/class-12 deck, "Motivation 1: a lock is only as fast as its slowest holder", "Pitfalls 1: CAS loops"; Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §3.8

Q: Consider a Treiber stack whose `Push` and `TryPop` retry a CAS on a shared head, and a single-producer/single-consumer ring that uses no CAS. Which classification of their progress guarantees is correct?
- The stack is lock-free, since some CAS always succeeds though one thread may retry forever; the ring is wait-free
- The stack is wait-free, since every CAS eventually succeeds for each thread; the ring is only obstruction-free
- Both are blocking, since a thread preempted between its read and its CAS stops the others until it runs again
- Both are wait-free, since neither takes a lock, and the absence of locks is what defines wait-freedom in the course
<!-- YW5zOjA= -->
> In the stack, a CAS fails only because another thread's CAS succeeded, so the system always progresses, but one unlucky thread can lose every round: lock-free, not wait-free. In the ring, each side finishes every call in a bounded number of its own steps (it returns false on full or empty), so both sides are wait-free. A preempted thread in the stack holds nothing, so it blocks no one; "no locks" alone only rules out blocking.
> Ref: rules/12_lock-free.md, Key concepts (Progress guarantees; SPSC ring buffer); Aula/class-12 deck, "Proposition 2: a CAS retry loop is lock-free, not wait-free", "Proposition 7: the ring is wait-free for both sides"

## formal-setup

Q: `Interlocked.CompareExchange(ref loc, value, comparand)` is applied to a field `loc` of a reference type `T` that overrides `Equals`. Which statement of what the call does is correct?
- It writes `value` if `loc.Equals(comparand)` holds, and returns `true` on success so the caller can branch on the result
- It writes `value` if `loc` and `comparand` hash alike, and returns `value` so the caller can chain a further CAS on it
- It writes `value` unconditionally and returns the old value, leaving the comparison of old and expected to the caller
- It writes `value` if `loc` is the same reference as `comparand`, and returns the original: success iff that is `comparand`
<!-- YW5zOjM= -->
> CAS reads the location, writes the new value only if the old one equals the comparand, and returns the old value, all as one indivisible step and a full fence. For references the comparison is identity, not `Equals`: two different but equal objects do not match. Success is detected by comparing the returned value with `comparand`, which is also the value to retry with on failure.
> Ref: rules/12_lock-free.md, Key concepts (Atomic primitives); Aula/class-12 deck, "Definition 4: compare-and-swap", "CAS in machine code"; Richter 4e ch 29

Q: A single-producer/single-consumer ring has capacity $C = 2^k$ and 64-bit counters `head` (next item to read) and `tail` (next slot to write) that only grow. Which set of definitions is correct?
- Slot of index $i$ is $i \bmod C$ computed by a division; empty iff $\mathit{tail} - \mathit{head} = C$; full iff the two are equal
- Slot of index $i$ is $i \,\&\, C$; empty iff $\mathit{head} = \mathit{tail}$; full iff $\mathit{tail} - \mathit{head} = C - 1$, one slot wasted
- Slot of index $i$ is $i \,\&\, (C-1)$; empty iff $\mathit{head} = \mathit{tail}$; full iff $\mathit{tail} - \mathit{head} = C$
- Slot of index $i$ is $i \,\&\, (C-1)$; empty iff $\mathit{tail} - \mathit{head} = C$; full iff $\mathit{head} = \mathit{tail} + 1$
<!-- YW5zOjI= -->
> With $C$ a power of two, $i \bmod C = i \,\&\, (C-1)$, so the slot is a mask, not a division. Because the counters never wrap, $\mathit{tail} - \mathit{head}$ is the exact number of items: zero means empty, $C$ means full, and no slot has to be wasted to tell the two apart. Masking with $C$ itself selects one bit, not a slot.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer); Aula/class-12 deck, "Design: a single-producer single-consumer ring"

## conditions

Q: A single-producer/single-consumer ring publishes items using only `Volatile` reads and writes of `head` and `tail`, with no CAS. Under which condition is that correct?
- Exactly one thread enqueues and one dequeues, so `tail` and `head` each have a single writer and no update can race
- Any number of producers may enqueue, provided each one reads `tail` with `Volatile.Read` before writing its slot
- Any number of consumers may dequeue, since reading a slot twice is harmless once `head` is padded on its own line
- Exactly one producer is used while consumers may be many, since only the writes to `tail` need to be serialized
<!-- YW5zOjA= -->
> CAS exists to arbitrate between several writers of one variable. In the ring only the producer writes `tail` and only the consumer writes `head`, so no variable has two writers and acquire/release is enough to order the slot accesses. A second producer makes `tail` a two-writer variable: both can claim the same slot and one item is lost, silently. The contract (one dedicated thread per side) must be enforced and documented.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer); Aula/class-12 deck, "Definition 7: producer/consumer contracts", "Proposition 7: the ring is wait-free for both sides"

Q: A Treiber stack in C# pops by CAS-ing `_head` from a node `h` it read to `h.Next`. Under which condition can the classic ABA failure (head goes A, B, A between that read and the CAS) not occur?
- When `_head` is read with `Volatile.Read`, since an acquire read always returns the latest node and so sees any change
- When the CAS compares nodes with `Equals`, since logically equal nodes have equal contents and may safely be swapped
- When nodes come from a pool after use, since pooled nodes keep their identity and so a stale reference is detected
- When every push allocates a fresh node and none is pooled, since a thread still holding `h` keeps the GC from reusing it
<!-- YW5zOjM= -->
> CAS checks "same value", not "nothing happened". ABA needs node A's identity to come back after A was removed; with fresh nodes, the delayed thread's reference keeps A alive, so no new node can be A. Pooling or using array indices brings ABA back (fix: a version tag packed with the index). An acquire read does not stop changes after it, and CAS compares references, never `Equals`.
> Ref: rules/12_lock-free.md, Key concepts (ABA); Aula/class-12 deck, "ABA on a stack", "Proposition 4: the GC removes classic ABA for fresh nodes"; Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §10.6

## assumptions

Q: A CAS retry loop retries at once after each failure, assuming the thread it competes with runs on another core. What breaks when that fails (SMT siblings, or more threads than cores), and what does the course use?
- Nothing breaks, since a failed CAS costs only a few cycles and the competing thread always runs on another core anyway
- The spinner burns the core (or shared units) the other thread needs; `SpinWait.SpinOnce()` pauses, then yields
- The CAS starts failing silently on SMT siblings, so the loop must switch to a `lock` whenever `ProcessorCount` is odd
- The CAS loses its full-fence semantics on a shared core, so a `Thread.MemoryBarrier()` must follow each retry
<!-- YW5zOjE= -->
> Tight spinning assumes the thread you wait for is making progress elsewhere. On SMT siblings it competes for the same execution units, and with more threads than cores it may not be scheduled at all while you spin. `SpinWait.SpinOnce()` escalates from a pause to yielding to the scheduler and finally to `Thread.Sleep(1)`; for long producer/consumer waits that last phase can put both sides in a sleep lockstep (the deck measured about 200× slower), so pass `sleep1Threshold: -1` or block properly instead. Exponential backoff with jitter or removing the hot spot also help. CAS stays correct and a full fence on every core.
> Ref: rules/12_lock-free.md, Key concepts (Contention), Common pitfalls; Aula/class-12 deck, "Remedies for contention", "Empirical side 2: the SpinWait lockstep, measured"

Q: In the cached-index SPSC ring, the producer tests "full" against a private copy of `head` that it refreshes, with one acquire read, only when the ring looks full. Which assumption makes this safe, and what does it buy?
- That the consumer never runs ahead of the producer, so the copy always equals `head`; it buys dropping the acquire read entirely
- That `head` is padded onto its own line, so the copy cannot go stale; it buys skipping the release write of `tail` as well
- That `head` only grows, so a stale copy is a lower bound and "not full" by it is true; it buys one cross-core read per refill
- That x86 keeps stores in order, so the copy is always current; it buys correctness on x86, while Arm64 needs the plain ring
<!-- YW5zOjI= -->
> Since `head` never decreases, $t - \mathit{headCache} \ge t - \mathit{head}$: if the copy says "not full", the ring is not full. The refresh is the same acquire read as before and publication still goes through the release write of `tail`, so the correctness proof is unchanged; the consumer mirrors it with a copy of `tail`. The producer now reads the consumer's line about once per lap instead of once per item: on the deck's laptop 435 ms against 974 ms for the plain padded ring, about 7% ahead of `ConcurrentQueue`.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer); Aula/class-12 deck, "The ring with cached indices", "Why the cached ring is still correct — and faster"

## formal-results

Q: Which statement of linearizability, applied to the `Push` of a Treiber stack that loops on a CAS of the shared head, is correct and complete?
- Each operation appears to take effect at its invocation, so `Push` calls are ordered by the instant at which each started
- Each operation appears to take effect at its response, so `Push` calls are ordered by the instant at which each returned
- Each operation appears to take effect atomically at one instant between its call and return: for `Push`, the successful CAS
- Operations appear atomic only when they do not overlap, so overlapping `Push` calls may interleave their partial effects
<!-- YW5zOjI= -->
> Linearizability places each operation's effect at a single instant, the linearization point, inside its own invocation-response interval, so overlapping calls can be ordered by those points. For `Push` the point is the successful CAS: before it the node is invisible, after it the node is the head. Invocation or response order is not the definition, and overlapping operations are exactly the case the definition is for.
> Ref: rules/12_lock-free.md, Key concepts (Progress guarantees); Aula/class-12 deck, "Definition 2: linearizability", "Proposition 3: the Treiber stack is linearizable and lock-free"; Herlihy, Shavit et al., The Art of Multiprocessor Programming 2e, §3.4

Q: In a single-producer/single-consumer ring, the producer writes slot $s$ and then release-writes `tail` $= s+1$; the consumer acquire-reads `tail`. Which statement of the guarantee is correct and complete?
- If the consumer's acquire read of `tail` returns a value above $s$, it sees what was written to slot $s$ before the release
- Once the producer has run its release write, every later plain read of slot $s$ by the consumer sees its contents
- The consumer sees slot $s$ after any read of `tail` above $s$, plain or acquire, since x86 and Arm64 keep stores in order
- The consumer sees slot $s$ only if `tail` is updated with `Interlocked.Increment`, since a release write is not a fence
<!-- YW5zOjA= -->
> The release keeps the slot write before the new `tail`; the acquire keeps the slot read after the `tail` read. The pair works only when the acquire actually observes the released value (or a later one): then the slot is visible. "Later in time" alone is not a guarantee, Arm64 may reorder plain stores, and no full fence or atomic is needed, which is why the ring uses no `Interlocked` at all.
> Ref: rules/12_lock-free.md, Key concepts (SPSC ring buffer); Aula/class-12 deck, "Proposition 6: the ring is a correct FIFO without any RMW", "The ring in machine code: no atomics at all"; Richter 4e ch 29

## empirics

Q: A lock-free queue is stress-tested by having the producer enqueue $0, 1, \ldots, N-1$ while the consumer asserts each item is the next number. What does this catch that checking the sum of all items does not, and how is it run?
- It catches slow paths only; correctness is shown by the sum, so one short run in Debug with a large buffer is enough
- It catches lost items only; duplicated or reordered items keep the order intact, so it runs once on x86 alone
- It catches false sharing between `head` and `tail`, so it should run with the indices padded apart and a small $N$
- Lost, duplicated or reordered items fail at once; run it long, with small and large buffers, in Release and on Arm64
<!-- YW5zOjM= -->
> A sum is blind to order and can hide a lost item behind a duplicate; a sequence check fails on the first item that is missing, repeated or out of order. Races hide, so the test runs long ($N = 10^8$ in the lab), with a small buffer to hit full/empty constantly and a large one, in Release and Debug (the JIT reorders differently), and on Arm64 when possible. False sharing is a speed issue, not a correctness one.
> Ref: rules/12_lock-free.md, Key concepts (Testing); Aula/class-12 deck, "Empirical side 1: how to stress-test lock-free code", "Worked example 5: the stress test (e)"

Q: An SPSC ring that publishes `tail` with a plain write instead of `Volatile.Write` passes a $10^8$-operation stress test on an x86 machine. What should you conclude?
- That the release write is redundant on every platform, since a test of $10^8$ operations would expose any reordering
- Little: x86 does not reorder the two stores, so the bug hides there; it can show on Arm64 or after a JIT reordering
- That the ring is correct on x86 forever, since neither the JIT nor the CPU may reorder stores on any x86 machine
- That the bug is false sharing, since only cache-line effects can differ between an x86 machine and an Arm64 one
<!-- YW5zOjE= -->
> x86-TSO keeps a store ordered before a later store, so the slot write happens to become visible before the plain `tail` write; Arm64 may reorder them, and the JIT may reorder plain accesses on any CPU. A passing test does not prove correctness: run on Arm64 when you can, and write the invariant (who writes what, which release pairs with which acquire) next to the code.
> Ref: rules/12_lock-free.md, Common pitfalls, Key concepts (Testing); Aula/class-12 deck, "Worked example 5: the stress test (e)", "Pitfalls 3: waiting, contracts, testing"
