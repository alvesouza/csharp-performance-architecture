// L09 checks: deterministic GC facts behind Questions 6-10 of lista-L09-gc-internals.
// Run: dotnet run -c Release   (Workstation GC). Asserts facts; timings are printed, not asserted.
using System.Diagnostics;
using System.Runtime;
using System.Runtime.CompilerServices;

static void Check(bool ok, string what) { Console.WriteLine($"{(ok ? "ok  " : "FAIL")} {what}"); if (!ok) Environment.Exit(1); }
static void FullGc() { GC.Collect(); GC.WaitForPendingFinalizers(); GC.Collect(); }

// --- LOH: born in gen2, freed only by a gen2 GC -------------------------------------------
WeakReference loh = MakeLoh();
Check(GC.GetGeneration(loh.Target!) == 2, "byte[100_000] is reported as generation 2 (LOH)");
int lohC2 = GC.CollectionCount(2); GC.Collect(0); GC.Collect(1);
Console.WriteLine($"     gen2 GCs during the gen0+gen1 collections: {GC.CollectionCount(2) - lohC2}");
Check(GC.CollectionCount(2) == lohC2 && loh.IsAlive, "unreachable LOH array survives gen0 and gen1 GCs (no gen2 GC in between)");
GC.Collect(2);
Check(!loh.IsAlive, "the same array is freed by a gen2 GC");

// --- Promotion: gen0 -> gen1 -> gen2 -------------------------------------------------------
object survivor = new object();
int g0 = GC.GetGeneration(survivor); GC.Collect(0); int g1 = GC.GetGeneration(survivor); GC.Collect(1); int g2 = GC.GetGeneration(survivor);
Check(g0 == 0 && g1 == 1 && g2 == 2, $"promotion of a survivor: {g0} -> {g1} -> {g2}");
GC.KeepAlive(survivor);

// --- Finalization: an extra GC and the finalizer thread ----------------------------------
Finalizable.Count = 0;
WeakReference longRef = MakeFinalizable(dispose: false);
GC.Collect(); GC.WaitForPendingFinalizers();
Check(Finalizable.Count == 1, "first GC: the finalizer ran (object was queued, not freed)");
Check(longRef.IsAlive, "long weak reference still alive after the first GC (memory not reclaimed yet)");
GC.Collect();
Check(!longRef.IsAlive, "second GC reclaims it");

Finalizable.Count = 0;
WeakReference disposed = MakeFinalizable(dispose: true);
GC.Collect(); GC.WaitForPendingFinalizers();
Check(Finalizable.Count == 0 && !disposed.IsAlive, "Dispose + SuppressFinalize: no finalizer, reclaimed by the first GC");

Finalizable.Count = 0;
for (int i = 0; i < 10_000; i++) _ = new Finalizable();
FullGc();
Check(Finalizable.Count == 10_000, "10,000 undisposed objects -> 10,000 finalizer calls");

// --- Object graph vs struct array --------------------------------------------------------
const int N = 1_000_000;
long before = GC.GetAllocatedBytesForCurrentThread();
NodeObj? head = null;
for (int i = 0; i < N; i++) head = new NodeObj { Next = head, Weight = i };
long graphBytes = GC.GetAllocatedBytesForCurrentThread() - before;
Console.WriteLine($"     object graph: {graphBytes:N0} B allocated for {N:N0} nodes ({graphBytes / (double)N:F1} B/node)");
Check(graphBytes >= 32L * N && graphBytes < 32L * N + 1024, "class node = 32 B each (16 B header+MT, 8 B ref, 4 B float, 4 B padding); < 1 KB of unrelated runtime allocations tolerated");

before = GC.GetAllocatedBytesForCurrentThread();
var arr = new NodeVal[N];
for (int i = 0; i < N; i++) arr[i] = new NodeVal { Next = i - 1, Weight = i };
long arrBytes = GC.GetAllocatedBytesForCurrentThread() - before;
Console.WriteLine($"     struct array: {arrBytes:N0} B allocated");
Check(arrBytes >= 8L * N + 24 && arrBytes < 8L * N + 24 + 1024, "struct array = one object: 24 B header+MT+length + 8 B per element");
Check(GC.GetGeneration(arr) == 2, "the 8 MB struct array lives in the LOH (gen2)");

double graphMs = TimeFullGc(), arrMs;
GC.KeepAlive(head);
head = null;
FullGc();
arrMs = TimeFullGc();
GC.KeepAlive(arr);
Console.WriteLine($"     full blocking GC with the graph live: {graphMs:F2} ms; with only the struct array live: {arrMs:F2} ms (machine-dependent)");

// --- No-GC region ------------------------------------------------------------------------
int cBefore = GC.CollectionCount(0);
bool started = GC.TryStartNoGCRegion(16 * 1024 * 1024);   // may run a GC itself to make room
int c0 = GC.CollectionCount(0);
Console.WriteLine($"     GCs performed by TryStartNoGCRegion itself: {c0 - cBefore}");
Check(started && GCSettings.LatencyMode == GCLatencyMode.NoGCRegion, "TryStartNoGCRegion(16 MB) -> LatencyMode NoGCRegion");
var keep = new List<byte[]>();
for (int i = 0; i < 1024; i++) keep.Add(new byte[1000]);   // ~1 MB, well inside the budget
Check(GC.CollectionCount(0) == c0, "no GC inside the region while allocating within the budget");
GC.EndNoGCRegion();
Check(GCSettings.LatencyMode != GCLatencyMode.NoGCRegion, "EndNoGCRegion restores the previous latency mode");

// --- POH and uninitialized arrays --------------------------------------------------------
byte[] pinned = GC.AllocateArray<byte>(4096, pinned: true);
Console.WriteLine($"     GC.GetGeneration(POH array) = {GC.GetGeneration(pinned)}");
double[] scratch = GC.AllocateUninitializedArray<double>(1 << 20);
Check(scratch.Length == 1 << 20, "AllocateUninitializedArray returns the requested length");

Console.WriteLine($"     server GC = {GCSettings.IsServerGC}, latency mode = {GCSettings.LatencyMode}");
Console.WriteLine("ALL CHECKS PASSED");

static double TimeFullGc()
{
    var sw = Stopwatch.StartNew(); GC.Collect(2, GCCollectionMode.Forced, blocking: true, compacting: true); return sw.Elapsed.TotalMilliseconds;
}

[MethodImpl(MethodImplOptions.NoInlining)]
static WeakReference MakeLoh() => new WeakReference(new byte[100_000]);

[MethodImpl(MethodImplOptions.NoInlining)]
static WeakReference MakeFinalizable(bool dispose)
{
    var f = new Finalizable();
    if (dispose) f.Dispose();
    return new WeakReference(f, trackResurrection: true);
}

sealed class Finalizable : IDisposable
{
    public static int Count;
    public void Dispose() => GC.SuppressFinalize(this);
    ~Finalizable() => Interlocked.Increment(ref Count);
}

sealed class NodeObj { public NodeObj? Next; public float Weight; }
struct NodeVal { public int Next; public float Weight; }




