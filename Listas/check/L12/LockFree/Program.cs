// L12 checks (lista-L12-lock-free.tex, Questions 8-11). Run: dotnet run -c Release
// Asserts only deterministic facts (final values, orderings, call counts); no timings.
using System.Collections.Concurrent;
using System.Numerics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Threading.Channels;

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); Console.WriteLine("ok   " + what); }

// ---------- Q8: CAS retry loop (InterlockedMax) ----------
long max = long.MinValue; int attempts = 0;
void InterlockedMax(ref long target, long value)
{
    long current = Volatile.Read(ref target);
    while (value > current)
    {
        Interlocked.Increment(ref attempts);                         // counts CAS attempts (for the report only)
        long seen = Interlocked.CompareExchange(ref target, value, current);
        if (seen == current) return;                                 // linearization point
        current = seen;
    }
}
var rnd = new Random(12);
int[] values = Enumerable.Range(0, 4_000_000).Select(_ => rnd.Next()).ToArray();
Parallel.For(0, 8, t => { for (int i = t; i < values.Length; i += 8) InterlockedMax(ref max, values[i]); });
Check(max == values.Max(), $"Q8 InterlockedMax over 8 threads = {max} = values.Max()");
Console.WriteLine($"     CAS attempts {attempts:N0} for {values.Length:N0} calls (most calls never CAS: value <= current)");

// ---------- Q9: ABA on an index-based pool stack, replayed step by step ----------
// Nodes live in arrays; head is an index (-1 = empty). Thread 1's TryPop is split at the point where it is delayed.
{
    int[] next = new int[4]; int head;
    void Push(int n) { next[n] = head; head = n; }                   // single-threaded helpers for the other thread
    int Pop() { int h = head; head = next[h]; return h; }
    head = -1; Push(2); Push(1); Push(0);                            // stack: 0 -> 1 -> 2
    int t1Head = head, t1Next = next[t1Head];                        // T1 reads head=0, next=1, then is delayed
    int a = Pop(); int b = Pop(); Push(a);                           // T2: pop 0, pop 1, push 0 again (node 0 recycled)
    bool casOk = Interlocked.CompareExchange(ref head, t1Next, t1Head) == t1Head;   // T1 resumes: head is 0 again
    Check(casOk && head == 1 && b == 1, "Q9 plain index CAS succeeds (ABA) and makes popped node 1 the head again");

    // Same interleaving with a version tag packed with the index into one long.
    static long Pack(int idx, int ver) => ((long)ver << 32) | (uint)idx;
    static int Idx(long v) => (int)(uint)v;
    long tagged = 0; int[] nxt = new int[4];
    void PushT(int n) { long h = tagged; nxt[n] = Idx(h); tagged = Pack(n, (int)(h >> 32) + 1); }
    int PopT() { long h = tagged; int i = Idx(h); tagged = Pack(nxt[i], (int)(h >> 32) + 1); return i; }
    tagged = Pack(-1, 0); PushT(2); PushT(1); PushT(0);
    long seen = tagged; int seenNext = nxt[Idx(seen)];
    int a2 = PopT(); PopT(); PushT(a2);
    bool casTagged = Interlocked.CompareExchange(ref tagged, Pack(seenNext, (int)(seen >> 32) + 1), seen) == seen;
    Check(!casTagged && Idx(tagged) == 0 && (tagged >> 32) == 6, "Q9 tagged CAS fails (version 3 -> 6), head stays 0");
}

// ---------- Q10: SPSC ring buffer stress test ----------
{
    const long N = 50_000_000;
    var ring = new SpscRing<long>(1024);
    long received = 0, outOfOrder = 0;
    var consumer = new Thread(() =>
    {
        long expected = 0; var spin = new SpinWait();
        while (expected < N)
        {
            if (ring.TryDequeue(out long v)) { if (v != expected) outOfOrder++; expected++; spin.Reset(); }
            else spin.SpinOnce(sleep1Threshold: -1);   // never Sleep(1): plain SpinOnce falls into a Sleep(1) lockstep (minutes per run)
        }
        received = expected;
    });
    consumer.Start();
    var pspin = new SpinWait();
    for (long i = 0; i < N; i++) { while (!ring.TryEnqueue(i)) pspin.SpinOnce(sleep1Threshold: -1); pspin.Reset(); }
    consumer.Join();
    Check(received == N && outOfOrder == 0, $"Q10 SPSC ring: {N:N0} items, strictly increasing, 0 out of order");
    var small = new SpscRing<string>(4);
    Check(small.TryEnqueue("a") && small.TryEnqueue("b") && small.TryEnqueue("c") && small.TryEnqueue("d") && !small.TryEnqueue("e"),
          "Q10 capacity 4: fifth enqueue reports full");
    try { _ = new SpscRing<int>(1000); Check(false, "non power of two rejected"); }
    catch (ArgumentException) { Check(true, "Q10 capacity 1000 rejected (not a power of two)"); }
}

// ---------- Q11: GetOrAdd factory races, Lazy<T> fix, bounded channel ----------
{
    int factoryRuns = 0;
    var dict = new ConcurrentDictionary<string, int>();
    using var gate = new Barrier(2);
    int Factory(string k) { Interlocked.Increment(ref factoryRuns); gate.SignalAndWait(); return k.Length; }   // both threads inside the factory at once
    var t1 = Task.Run(() => dict.GetOrAdd("key", Factory));
    var t2 = Task.Run(() => dict.GetOrAdd("key", Factory));
    Task.WaitAll(t1, t2);
    Check(factoryRuns == 2 && t1.Result == 3 && t2.Result == 3 && dict.Count == 1, "Q11 GetOrAdd: factory ran 2 times, one value stored");

    int lazyRuns = 0;
    var lazyDict = new ConcurrentDictionary<string, Lazy<int>>();
    using var gate2 = new Barrier(2);
    Lazy<int> MakeLazy(string k) { gate2.SignalAndWait(); return new Lazy<int>(() => { Interlocked.Increment(ref lazyRuns); return k.Length; }); }
    var l1 = Task.Run(() => lazyDict.GetOrAdd("key", MakeLazy).Value);
    var l2 = Task.Run(() => lazyDict.GetOrAdd("key", MakeLazy).Value);
    Task.WaitAll(l1, l2);
    Check(lazyRuns == 1 && l1.Result == 3 && l2.Result == 3, "Q11 Lazy<T> values: expensive body ran once");

    var ch = Channel.CreateBounded<int>(new BoundedChannelOptions(2) { FullMode = BoundedChannelFullMode.Wait, SingleReader = true, SingleWriter = true });
    Check(ch.Writer.TryWrite(1) && ch.Writer.TryWrite(2) && !ch.Writer.TryWrite(3), "Q11 bounded(2): third TryWrite refused");
    var pending = ch.Writer.WriteAsync(3);
    Check(!pending.IsCompleted, "Q11 WriteAsync(3) waits while the channel is full (backpressure)");
    Check(ch.Reader.TryRead(out int first) && first == 1, "Q11 reader takes 1");
    pending.AsTask().Wait();
    Check(ch.Reader.TryRead(out int x2) && x2 == 2 && ch.Reader.TryRead(out int x3) && x3 == 3, "Q11 pending write completed after a read; order 1,2,3");
}
Console.WriteLine("ALL CHECKS PASSED");

[StructLayout(LayoutKind.Explicit, Size = 128)]
internal struct PaddedLong { [FieldOffset(64)] public long Value; }

/// <summary>Single-producer/single-consumer ring (rules/12_lock-free.md). One producer thread calls TryEnqueue, one consumer thread calls TryDequeue.</summary>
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

    public bool TryEnqueue(T item)
    {
        long tail = _tail.Value;
        if (tail - Volatile.Read(ref _head.Value) == _buffer.Length) return false;   // full
        _buffer[(int)(tail & _mask)] = item;
        Volatile.Write(ref _tail.Value, tail + 1);                                    // release: slot visible
        return true;
    }

    public bool TryDequeue(out T item)
    {
        long head = _head.Value;
        if (Volatile.Read(ref _tail.Value) == head) { item = default!; return false; } // empty (acquire)
        int i = (int)(head & _mask);
        item = _buffer[i];
        if (RuntimeHelpers.IsReferenceOrContainsReferences<T>()) _buffer[i] = default!;
        Volatile.Write(ref _head.Value, head + 1);
        return true;
    }
}
