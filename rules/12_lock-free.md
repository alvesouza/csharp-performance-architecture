# Unit 12 - Lock-free synchronization and concurrent data structures

> **Class** - 12 (deck: Aula/class-12/class-12-lock-free.pdf; lab: Labs/lab-12-lock-free/)
> **Main book** - CS:APP 3e 12.5 (Synchronizing Threads with Semaphores), 12.7 (Other Concurrency Issues: thread safety, races, deadlocks); Richter 4e ch 29 Primitive Thread Synchronization Constructs (Interlocked, volatile, spin locks)
> **Other refs** - Richter 4e ch 30 Hybrid Thread Synchronization Constructs; Albahari ch 22 Advanced Threading; Herlihy, Shavit, Luchangco, Spear, *The Art of Multiprocessor Programming* 2e (2021, on disk, EPUB; has exercises) Ch. 2 (Mutual exclusion), Ch. 3 (Concurrent objects: linearizability, progress conditions), Ch. 5 (The relative power of primitive synchronization operations), Ch. 7 (Spin locks and contention), Ch. 10 (Queues, memory management, and the ABA problem), Ch. 11 (Stacks and elimination), Ch. 13 (Concurrent hashing and natural parallelism); Duffy, *Concurrent Programming on Windows* (2009) Ch. 10 (Memory Models and Lock Freedom), Ch. 11 (Concurrency Hazards), Ch. 12 (Parallel Containers); McKenney (ed.), *Is Parallel Programming Hard, And, If So, What Can You Do About It?* (perfbook, v2025.12.18a, on disk, free) Ch. 9 (Deferred Processing: §9.2 Reference Counting, §9.3 Hazard Pointers, §9.5 RCU), Ch. 14 (Advanced Synchronization, §14.2 Non-Blocking Synchronization); Toub, *Performance Improvements in .NET 10* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/> and *in .NET 11* <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/> (threading sections); `System.Threading.Channels` docs <https://learn.microsoft.com/en-us/dotnet/core/extensions/channels>; dotnet/runtime sources of `ConcurrentQueue<T>` and `ConcurrentDictionary<TKey,TValue>` (<https://github.com/dotnet/runtime>)
> **Model course** - MIT 6.172 L16 (Nondeterministic Parallel Programming), L17 (Synchronization Without Locks); Cornell CS 3410 assignment 11 (Concurrent Hash Table); CMU 15-213 L23 (Synchronization: Advanced)

---

## Learning goals

- Write correct compare-and-swap (CAS) retry loops with `Interlocked.CompareExchange` and explain when they beat a lock.
- Classify an algorithm as blocking, obstruction-free, lock-free or wait-free, and state what linearizability means for it.
- Explain the ABA problem and why the GC removes its classic form for reference-based nodes but not for index- or pool-based structures.
- Describe the internals of `ConcurrentQueue<T>`, `ConcurrentDictionary<,>` and `Channel<T>`, and pick among them.
- Build and stress-test a single-producer/single-consumer ring buffer with `Volatile` acquire/release.

## Key concepts

**Atomic primitives.** *CAS* `CompareExchange(ref loc, new, expected)` writes `new` only if `loc == expected` and returns the value seen; x86 `lock cmpxchg`, Arm64 `casal` (LSE atomics, used where the CPU has them) or an `ldaxr`/`stlxr` *load-linked/store-conditional* loop. Also `Interlocked.Add`/`Increment`/`Exchange`/`And`/`Or`. All are full fences in .NET (unit 11).

**CAS loop pattern.** Read the current value, compute the new one, CAS; on failure, retry with the value CAS returned. Correct only if the computation is pure (no side effects that would repeat on retry).

**Progress guarantees.** *Blocking*: a thread holding a lock can stop everyone (preemption, page fault, priority inversion). *Obstruction-free*: a thread running alone finishes. *Lock-free*: some thread always makes progress (system-wide), individual threads may starve. *Wait-free*: every thread finishes in a bounded number of its own steps. **Linearizability**: each operation appears to take effect atomically at one instant between its invocation and response (the *linearization point*, usually the successful CAS).

**ABA.** Thread 1 reads `A`, is delayed; others change `A→B→A` (e.g., pop node A, free it, reuse its memory for a new push). Thread 1's CAS succeeds on a stale assumption. In C#, a node object cannot be reused while any thread still holds a reference to it, so a Treiber stack with fresh nodes has no ABA; but ABA returns with **indices into arrays, pooled nodes, or packed integers** — fix with version counters (pack tag + index into a `long`) or by not recycling.

**Contention.** Lock-free does not mean fast: all threads CAS-ing one location serialize on that cache line, and failed CAS attempts waste work. Remedies: backoff (`SpinWait.SpinOnce()` spins, then yields, then sleeps), sharding/striping (per-core counters merged on read), batching, and elimination (matching a push with a pop without touching the shared head).

**BCL structures.**
- `ConcurrentQueue<T>`: a linked list of fixed-size array segments; each slot carries a sequence number so producers and consumers claim slots with CAS on head/tail indices (design in the style of a bounded MPMC queue); indices are padded to avoid false sharing. Lock-free for enqueue/dequeue in the common case; a full segment links a new, larger one.
- `ConcurrentDictionary<TKey,TValue>`: lock-free reads; writes take one of a set of striped locks (by hash). `GetOrAdd(key, factory)` may run the factory more than once under a race; only one result is stored.
- `ConcurrentBag<T>`: per-thread lists, good when the same thread produces and consumes.
- `System.Threading.Channels`: async producer/consumer queues. `Channel.CreateBounded` applies **backpressure** (`BoundedChannelFullMode.Wait`), `SingleReader`/`SingleWriter` options select cheaper implementations; readers `await` instead of spinning.

**SPSC ring buffer.** Array of capacity $2^k$, producer owns `tail`, consumer owns `head`. Producer: check not full (`tail - Volatile.Read(head) < capacity`), write the slot, then `Volatile.Write(tail, tail+1)` (release publishes the slot). Consumer: `Volatile.Read(tail) != head` (acquire), read the slot, `Volatile.Write(head, head+1)`. Index $= \text{seq} \mathbin{\&} (2^k - 1)$; 64-bit counters never wrap in practice. Head and tail on separate cache lines; optionally cache the other side's last-seen index to avoid reading its line on every operation. It is wait-free for both sides and allocation-free.

**Testing.** Races hide. Stress with $10^8$ operations, payloads that encode a sequence number (consumer asserts strictly increasing), on Arm64 as well as x86 if possible, in Release, with different thread counts and capacities.

## Common pitfalls

- A CAS loop body with side effects (allocations, logging, I/O) that repeat on every failed attempt.
- Reading a shared field twice in one iteration (once for the check, once for the CAS) and acting on two different values.
- Assuming "lock-free" means "faster than `lock`": under low contention `lock` is a few uncontended atomics; under high contention both serialize.
- Recycling nodes or array slots in a lock-free structure without a version tag (ABA).
- A ring buffer whose head and tail share a cache line, or whose slots are not cleared, keeping references alive for the GC.
- Spinning without `SpinWait` (burns the core that the other thread needs, especially with SMT).
- Using `ConcurrentQueue` + polling where a `Channel` with `await` gives backpressure and no busy wait.
- Testing only on x86, where TSO hides missing release/acquire that Arm64 will expose.

## Code patterns

CAS loop: atomic maximum.

```csharp
static void InterlockedMax(ref long target, long value)
{
    long current = Volatile.Read(ref target);
    while (value > current)
    {
        long seen = Interlocked.CompareExchange(ref target, value, current);
        if (seen == current) return;   // linearization point
        current = seen;                // someone else won: retry with what they wrote
    }
}
```

Treiber stack (no ABA: nodes are never reused while referenced):

```csharp
public sealed class LockFreeStack<T>
{
    private sealed class Node(T value) { public readonly T Value = value; public Node? Next; }
    private Node? _head;

    public void Push(T value)
    {
        var node = new Node(value);
        var spin = new SpinWait();
        while (true)
        {
            Node? head = Volatile.Read(ref _head);
            node.Next = head;
            if (Interlocked.CompareExchange(ref _head, node, head) == head) return;
            spin.SpinOnce();
        }
    }

    public bool TryPop(out T value)
    {
        var spin = new SpinWait();
        while (true)
        {
            Node? head = Volatile.Read(ref _head);
            if (head is null) { value = default!; return false; }
            if (Interlocked.CompareExchange(ref _head, head.Next, head) == head) { value = head.Value; return true; }
            spin.SpinOnce();
        }
    }
}
```

SPSC ring buffer (one producer thread, one consumer thread):

```csharp
using System.Numerics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

[StructLayout(LayoutKind.Explicit, Size = 128)]   // 128-B stride, value at offset 64: its line holds only padding (rules/11)
internal struct PaddedLong { [FieldOffset(64)] public long Value; }

public sealed class SpscRing<T>
{
    private readonly T[] _buffer;
    private readonly int _mask;
    private PaddedLong _head;   // written by the consumer only
    private PaddedLong _tail;   // written by the producer only

    public SpscRing(int capacity)
    {
        if (!BitOperations.IsPow2(capacity)) throw new ArgumentException("Capacity must be a power of two.", nameof(capacity));
        _buffer = new T[capacity];
        _mask = capacity - 1;
    }

    public bool TryEnqueue(T item)                          // producer
    {
        long tail = _tail.Value;
        if (tail - Volatile.Read(ref _head.Value) == _buffer.Length) return false;   // full
        _buffer[(int)(tail & _mask)] = item;
        Volatile.Write(ref _tail.Value, tail + 1);          // release: slot is now visible
        return true;
    }

    public bool TryDequeue(out T item)                      // consumer
    {
        long head = _head.Value;
        if (Volatile.Read(ref _tail.Value) == head) { item = default!; return false; }   // empty (acquire)
        int i = (int)(head & _mask);
        item = _buffer[i];
        if (RuntimeHelpers.IsReferenceOrContainsReferences<T>()) _buffer[i] = default!;
        Volatile.Write(ref _head.Value, head + 1);
        return true;
    }
}
```

Bounded channel with backpressure:

```csharp
using System.Threading.Channels;

var channel = Channel.CreateBounded<int>(new BoundedChannelOptions(1024)
{
    SingleReader = true, SingleWriter = true, FullMode = BoundedChannelFullMode.Wait,
});
var consumer = Task.Run(async () =>
{
    long expected = 0;
    await foreach (int seq in channel.Reader.ReadAllAsync())
        if (seq != expected++) throw new InvalidOperationException($"Out of order at {seq}");
});
for (int i = 0; i < 1_000_000; i++) await channel.Writer.WriteAsync(i);
channel.Writer.Complete();
await consumer;
```

## Self-check questions

1. Define lock-free and wait-free. Which is the SPSC ring, and which is the Treiber stack?
2. Where is the linearization point of `Push` and of `TryPop` in the Treiber stack?
3. Construct an ABA interleaving for a stack whose nodes come from an index-based pool, and fix it with a version tag.
4. Why does the ring buffer need release on the index write and acquire on the index read? What breaks on Arm64 without them?
5. Explain why `GetOrAdd(key, factory)` may call the factory twice, and how to make an expensive factory run once.
6. Under heavy contention, why can a lock-free counter be slower than per-thread counters merged on read?
7. When would you choose `Channel<T>` over `ConcurrentQueue<T>`, and what does `BoundedChannelFullMode.Wait` give you?
8. Design a stress test that would catch a missing `Volatile.Write` in the ring buffer.
