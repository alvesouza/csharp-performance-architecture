// L11 Question 8: four ways to count from T threads, plus a range-partitioned parallel sum.
// Correctness is asserted; times are printed (machine-dependent).
using System.Collections.Concurrent;
using System.Diagnostics;
using System.Runtime.InteropServices;

const int T = 4;                 // worker threads (<= physical cores on the test machine)
const long N = 50_000_000;       // increments per worker

long Run(string name, Action<int> body)
{
    var threads = new Thread[T];
    for (int t = 0; t < T; t++) { int id = t; threads[t] = new Thread(() => body(id)); }
    var sw = Stopwatch.StartNew();
    foreach (var th in threads) th.Start();
    foreach (var th in threads) th.Join();
    sw.Stop();
    Console.WriteLine($"{name,-28} {sw.ElapsedMilliseconds,6} ms");
    return sw.ElapsedMilliseconds;
}

// (a) one shared atomic counter
long shared = 0;
long ta = Run("(a) Interlocked shared", _ => { for (long k = 0; k < N; k++) Interlocked.Increment(ref shared); });
if (shared != T * N) throw new Exception("(a) wrong total");

// (b) adjacent slots: 4 longs = 32 bytes, same cache line (or two adjacent ones)
var slots = new long[T];
long tb = Run("(b) adjacent long[] slots", t => { for (long k = 0; k < N; k++) slots[t]++; });
if (slots.Sum() != T * N) throw new Exception("(b) wrong total");

// (c) padded slots: one 128-byte element per worker, value at offset 64
var padded = new PaddedLong[T];
long tc = Run("(c) padded 128-B slots", t => { for (long k = 0; k < N; k++) padded[t].Value++; });
if (padded.Sum(p => p.Value) != T * N) throw new Exception("(c) wrong total");

// (d) local accumulation, one merge per worker
long total = 0;
long td = Run("(d) local + one merge", _ => { long local = 0; for (long k = 0; k < N; k++) local++; Interlocked.Add(ref total, local); });
if (total != T * N) throw new Exception("(d) wrong total");

Console.WriteLine($"ratios vs (c): a={(double)ta / tc:F1} b={(double)tb / tc:F1} d={(double)td / Math.Max(tc, 1):F2}");

// Range-partitioned parallel sum (Partitioner + localInit/localFinally) must equal the serial sum.
var data = new int[10_000_000];
var rng = new Random(11);
for (int i = 0; i < data.Length; i++) data[i] = rng.Next(-1000, 1000);
long serial = 0; foreach (int v in data) serial += v;
long par = 0;
Parallel.ForEach(Partitioner.Create(0, data.Length, 1 << 16), () => 0L,
    (range, _, local) => { for (int i = range.Item1; i < range.Item2; i++) local += data[i]; return local; },
    local => Interlocked.Add(ref par, local));
if (par != serial) throw new Exception("partitioned sum differs");
Console.WriteLine($"partitioned sum OK: {par} ({(data.Length + (1 << 16) - 1) / (1 << 16)} ranges)");
Console.WriteLine("ALL ASSERTS PASSED");

[StructLayout(LayoutKind.Explicit, Size = 128)]
struct PaddedLong { [FieldOffset(64)] public long Value; }
