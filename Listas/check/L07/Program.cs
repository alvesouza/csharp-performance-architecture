// L07 checks (lista-L07-data-oriented-layout.tex). Run: dotnet run -c Release
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

const int Reps = 100_000;

// Question 6: sizes of the particle layouts.
Console.WriteLine($"Unsafe.SizeOf<ParticleS>() = {Unsafe.SizeOf<ParticleS>()}");
Warm(() => new ParticleC());
Console.WriteLine($"bytes allocated per ParticleC = {PerCall(() => Sink.O = new ParticleC())}");
Console.WriteLine($"bytes allocated per ParticleS[1000] = {PerCall(() => Sink.O = new ParticleS[1000])}");
Console.WriteLine($"bytes allocated per ParticleC[1000] (references only) = {PerCall(() => Sink.O = new ParticleC[1000])}");

// Question 7: field order and padding.
Console.WriteLine($"SizeOf {{byte a; long b; byte c; int d}} = {Unsafe.SizeOf<S_BLBI>()}");
Console.WriteLine($"SizeOf {{long b; int d; byte a; byte c}} = {Unsafe.SizeOf<S_LIBB>()}");
Console.WriteLine($"SizeOf {{byte, long, byte}} = {Unsafe.SizeOf<S_BLB>()}, {{long, byte, byte}} = {Unsafe.SizeOf<S_LBB>()}");
Console.WriteLine($"SizeOf Pack=1 {{byte; uint}} = {Unsafe.SizeOf<WireHeader>()}");

// Question 8: which statements box (allocated bytes per execution; the result escapes to a static).
Console.WriteLine($"object o = 5           : {PerCall(() => Sink.O = (object)5)} B");
Console.WriteLine($"IComparable c = 5      : {PerCall(() => Sink.O = (IComparable)5)} B");
Console.WriteLine($"Compare<int>(5, 6)     : {PerCall(() => Sink.I = Compare(5, 6))} B");
Console.WriteLine($"$\"{{n}}\" (n = 12345)    : {PerCall(() => Sink.O = $"{Sink.N}")} B  (the result string itself)");
Console.WriteLine($"Sink.N.ToString()      : {PerCall(() => Sink.O = Sink.N.ToString())} B");
var dPlain = new Dictionary<KeyPlain, int> { [new KeyPlain(1, 2)] = 7 };
var dRec = new Dictionary<KeyRec, int> { [new KeyRec(1, 2)] = 7 };
Console.WriteLine($"Dictionary lookup, struct key without IEquatable: {PerCall(() => Sink.I = dPlain[new KeyPlain(1, 2)])} B");
Console.WriteLine($"Dictionary lookup, readonly record struct key   : {PerCall(() => Sink.I = dRec[new KeyRec(1, 2)])} B");

// Question 9: defensive copy through an `in` parameter.
var counter = new Counter();
int seen = BumpIn(in counter);
Console.WriteLine($"BumpIn(in c): returned {seen}, c.N afterwards = {counter.N}");
seen = BumpRef(ref counter);
Console.WriteLine($"BumpRef(ref c): returned {seen}, c.N afterwards = {counter.N}");

// Question 10: copy-mutation pitfall and the in-place fix.
var arr = new ParticleS[3];
var p = arr[0]; p.X = 1;
Console.WriteLine($"var p = arr[0]; p.X = 1;  -> arr[0].X = {arr[0].X}");
arr[0].X = 1;
Console.WriteLine($"arr[0].X = 1;             -> arr[0].X = {arr[0].X}");
var list = new List<ParticleS> { default, default };
Span<ParticleS> span = CollectionsMarshal.AsSpan(list);
for (int i = 0; i < span.Length; i++) span[i].X += 2;
Console.WriteLine($"CollectionsMarshal.AsSpan(list)[i].X += 2 -> list[0].X = {list[0].X}, list[1].X = {list[1].X}");

static double PerCall(Action a)
{
    a();                                              // JIT the delegate target first
    long before = GC.GetAllocatedBytesForCurrentThread();
    for (int i = 0; i < Reps; i++) a();
    return (GC.GetAllocatedBytesForCurrentThread() - before) / (double)Reps;
}
static void Warm(Action a) { for (int i = 0; i < 1000; i++) a(); }
static int Compare<T>(T x, T y) where T : IComparable<T> => x.CompareTo(y);
static int BumpIn(in Counter c) { c.Inc(); return c.N; }
static int BumpRef(ref Counter c) { c.Inc(); return c.N; }

public sealed class ParticleC { public float X, Y, Vx, Vy; }
public struct ParticleS { public float X, Y, Vx, Vy; }
public struct S_BLBI { public byte a; public long b; public byte c; public int d; }
public struct S_LIBB { public long b; public int d; public byte a; public byte c; }
public struct S_BLB { public byte a; public long b; public byte c; }
public struct S_LBB { public long b; public byte a; public byte c; }
[StructLayout(LayoutKind.Sequential, Pack = 1)] public struct WireHeader { public byte Version; public uint Length; }
public struct KeyPlain { public int A, B; public KeyPlain(int a, int b) { A = a; B = b; } }
public readonly record struct KeyRec(int A, int B);
public struct Counter { private int _n; public void Inc() => _n++; public readonly int N => _n; }
public static class Sink { public static object? O; public static int I; public static int N = 12345; }
