// L04 checks. Run: dotnet run -c Release
// Disassembly (Q9, Q8): $env:DOTNET_TieredCompilation=0; $env:DOTNET_JitDisasm="Bce* Combine1Inl"; dotnet run -c Release
using System.Diagnostics;
using System.Runtime.CompilerServices;

var rng = new Random(42);
double[] d = new double[10_001];
for (int i = 0; i < d.Length; i++) d[i] = 1.0 + (rng.NextDouble() - 0.5) * 1e-3;   // product stays near 1
var c = new Combiner(d);

// Q8 / Q10: every variant computes the same product (FP: within a relative tolerance)
double r1 = c.Combine1(), rInl = c.Combine1Inl(), r4 = Combiner.Combine4(d), r44 = Combiner.Combine4x4(d), r21a = Combiner.Combine2x1a(d);
foreach (double r in new[] { rInl, r4, r44, r21a })
    Debug.Assert(Math.Abs(r - r1) <= 1e-12 * Math.Abs(r1));
Check(Math.Abs(r4 - r1) <= 1e-12 * Math.Abs(r1) && Math.Abs(r44 - r1) <= 1e-12 * Math.Abs(r1)
      && Math.Abs(r21a - r1) <= 1e-12 * Math.Abs(r1) && rInl == r1, "Q8/Q10 variants agree");
Console.WriteLine($"combine1={r1:R} combine4={r4:R} 4x4={r44:R} 2x1a={r21a:R}");
Console.WriteLine($"bitwise equal: combine4==combine1 {r4 == r1}, 4x4==combine1 {r44 == r1}, 2x1a==combine1 {r21a == r1}");

// Q10: reassociation changes FP results; integer (wrapping) arithmetic is associative
double[] v = { 1e16, 1.0, -1e16, 1.0 };
double seq = ((v[0] + v[1]) + v[2]) + v[3];
double two = (v[0] + v[2]) + (v[1] + v[3]);
Console.WriteLine($"sequential={seq:R} two-accumulator={two:R}");
Check(seq == 1.0 && two == 2.0, "Q10 FP sum differs by association");
int[] iv = new int[1000]; for (int i = 0; i < iv.Length; i++) iv[i] = rng.Next();
int s1 = 0; foreach (int x in iv) s1 = unchecked(s1 + x);
int a0 = 0, a1 = 0, a2 = 0, a3 = 0;
for (int i = 0; i < iv.Length; i += 4) unchecked { a0 += iv[i]; a1 += iv[i + 1]; a2 += iv[i + 2]; a3 += iv[i + 3]; }
Check(s1 == unchecked(a0 + a1 + a2 + a3), "Q10 int sum identical with 4 accumulators");

// Q9: the BCE shapes return the expected sums
int[] a = new int[1000], b = new int[1000];
for (int i = 0; i < a.Length; i++) { a[i] = i; b[i] = 2 * i; }
Check(BceLength(a) == 499500 && BceParam(a, 1000) == 499500 && BceNext(a) == 499500 - 0
      && BceTwo(a, b) == 3 * 499500 && BceSlice(a, 1000) == 499500 && BceReverse(a) == 499500, "Q9 sums");
Console.WriteLine("L04: all checks passed");

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); Console.WriteLine("ok  " + what); }

[MethodImpl(MethodImplOptions.NoInlining)]
static int BceLength(int[] a) { int s = 0; for (int i = 0; i < a.Length; i++) s += a[i]; return s; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int BceParam(int[] a, int n) { int s = 0; for (int i = 0; i < n; i++) s += a[i]; return s; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int BceNext(int[] a) { int s = a[0]; for (int i = 0; i < a.Length - 1; i++) s += a[i + 1] - 0; return s; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int BceTwo(int[] a, int[] b) { int s = 0; for (int i = 0; i < a.Length; i++) s += a[i] + b[i]; return s; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int BceSlice(ReadOnlySpan<int> s, int n) { s = s[..n]; int t = 0; for (int i = 0; i < s.Length; i++) t += s[i]; return t; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int BceReverse(int[] a) { int s = 0; for (int i = a.Length - 1; i >= 0; i--) s += a[i]; return s; }

sealed class Combiner(double[] data)
{
    private readonly double[] _data = data;
    private double _acc;

    // combine1-like: non-inlinable accessor calls + accumulate through a field
    [MethodImpl(MethodImplOptions.NoInlining)]
    public double Combine1()
    {
        _acc = 1.0;
        for (int i = 0; i < Length(); i++) _acc *= Get(i);
        return _acc;
    }
    [MethodImpl(MethodImplOptions.NoInlining)] int Length() => _data.Length;
    [MethodImpl(MethodImplOptions.NoInlining)] double Get(int i) => _data[i];

    // same loop, accessors inlinable: does the field accumulator stay in memory?
    [MethodImpl(MethodImplOptions.NoInlining)]
    public double Combine1Inl()
    {
        _acc = 1.0;
        for (int i = 0; i < LengthI(); i++) _acc *= GetI(i);
        return _acc;
    }
    int LengthI() => _data.Length;
    double GetI(int i) => _data[i];

    public static double Combine4(ReadOnlySpan<double> d)
    {
        double acc = 1.0;
        for (int i = 0; i < d.Length; i++) acc *= d[i];
        return acc;
    }

    public static double Combine4x4(ReadOnlySpan<double> d)
    {
        double a0 = 1, a1 = 1, a2 = 1, a3 = 1;
        int i = 0;
        for (; i <= d.Length - 4; i += 4) { a0 *= d[i]; a1 *= d[i + 1]; a2 *= d[i + 2]; a3 *= d[i + 3]; }
        for (; i < d.Length; i++) a0 *= d[i];
        return (a0 * a1) * (a2 * a3);
    }

    public static double Combine2x1a(ReadOnlySpan<double> d)
    {
        double acc = 1.0;
        int i = 0;
        for (; i <= d.Length - 2; i += 2) acc *= d[i] * d[i + 1];
        for (; i < d.Length; i++) acc *= d[i];
        return acc;
    }
}
