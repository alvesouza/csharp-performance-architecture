// L10 checks (lista-L10-simd-intrinsics.tex, Questions 6-10). Run: dotnet run -c Release
// Every assertion is deterministic (fixed seed); nothing here is a timing.
using System.Numerics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Intrinsics;
using System.Runtime.Intrinsics.X86;

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); }

// ---- Q6: lanes and what this machine accelerates ----
Console.WriteLine($"Vector128<byte>.Count={Vector128<byte>.Count} Vector256<int>.Count={Vector256<int>.Count} " +
                  $"Vector256<double>.Count={Vector256<double>.Count} Vector512<float>.Count={Vector512<float>.Count}");
Console.WriteLine($"Vector<int>.Count={Vector<int>.Count} Vector128.HW={Vector128.IsHardwareAccelerated} " +
                  $"Vector256.HW={Vector256.IsHardwareAccelerated} Vector512.HW={Vector512.IsHardwareAccelerated} " +
                  $"Avx2={Avx2.IsSupported} Avx512F={Avx512F.IsSupported}");
Check(Vector128<byte>.Count == 16 && Vector256<int>.Count == 8 && Vector256<double>.Count == 4 && Vector512<float>.Count == 16, "lane counts");

// ---- Q7: Vector256 int sum, two accumulators, scalar tail ----
static int SumVector256(ReadOnlySpan<int> data)
{
    ref int start = ref MemoryMarshal.GetReference(data);
    nuint i = 0, n = (nuint)data.Length, step = (nuint)Vector256<int>.Count;
    int sum = 0;
    if (Vector256.IsHardwareAccelerated && n >= step)
    {
        Vector256<int> acc0 = Vector256<int>.Zero, acc1 = Vector256<int>.Zero;
        for (; i + 2 * step <= n; i += 2 * step)
        {
            acc0 += Vector256.LoadUnsafe(ref start, i);
            acc1 += Vector256.LoadUnsafe(ref start, i + step);
        }
        for (; i + step <= n; i += step) acc0 += Vector256.LoadUnsafe(ref start, i);
        sum = Vector256.Sum(acc0 + acc1);
    }
    for (; i < n; i++) sum += Unsafe.Add(ref start, i);
    return sum;
}
static int SumScalar(ReadOnlySpan<int> s) { int t = 0; foreach (int v in s) t += v; return t; }   // unchecked wrap

var rng = new Random(10);
for (int len = 0; len <= 100; len++)
{
    int[] a = new int[len];
    for (int k = 0; k < len; k++) a[k] = rng.Next(int.MinValue, int.MaxValue);
    Check(SumVector256(a) == SumScalar(a), $"int sum len={len}");
}
int[] big = new int[1_000_003];
for (int k = 0; k < big.Length; k++) big[k] = rng.Next(int.MinValue, int.MaxValue);
Check(SumVector256(big) == SumScalar(big), "int sum 1,000,003 (wraps)");
Console.WriteLine($"Q7 int sum of 1,000,003 random ints: vector={SumVector256(big)} scalar={SumScalar(big)} (equal)");

// ---- Q8: compare mask -> PopCount (count) and TrailingZeroCount (first index) ----
static int CountByte(ReadOnlySpan<byte> data, byte value)
{
    int i = 0, count = 0;
    if (Vector256.IsHardwareAccelerated)
    {
        Vector256<byte> target = Vector256.Create(value);
        for (; i <= data.Length - Vector256<byte>.Count; i += Vector256<byte>.Count)
            count += BitOperations.PopCount(Vector256.Equals(Vector256.Create(data[i..]), target).ExtractMostSignificantBits());
    }
    for (; i < data.Length; i++) count += data[i] == value ? 1 : 0;
    return count;
}
static int IndexOfByte(ReadOnlySpan<byte> data, byte value)
{
    int i = 0;
    if (Vector256.IsHardwareAccelerated)
    {
        Vector256<byte> target = Vector256.Create(value);
        for (; i <= data.Length - Vector256<byte>.Count; i += Vector256<byte>.Count)
        {
            uint mask = Vector256.Equals(Vector256.Create(data[i..]), target).ExtractMostSignificantBits();
            if (mask != 0) return i + BitOperations.TrailingZeroCount(mask);
        }
    }
    for (; i < data.Length; i++) if (data[i] == value) return i;
    return -1;
}
byte[] block = "the quick brown fox jumps over t"u8.ToArray();
Check(block.Length == 32, "block is 32 bytes");
uint m = Vector256.Equals(Vector256.Create(block), Vector256.Create((byte)'o')).ExtractMostSignificantBits();
Console.WriteLine($"Q8 mask('o')=0x{m:X8} popcount={BitOperations.PopCount(m)} tzcnt={BitOperations.TrailingZeroCount(m)}");
Check(m == 0x04021000u, "mask value");
Check(CountByte(block, (byte)'o') == 3 && IndexOfByte(block, (byte)'o') == 12, "count/index on block");
for (int len = 0; len <= 200; len++)
{
    byte[] b = new byte[len];
    rng.NextBytes(b);
    for (int k = 0; k < len; k++) b[k] &= 7;   // small alphabet: many matches
    for (byte v = 0; v < 9; v++)
    {
        Check(CountByte(b, v) == b.AsSpan().Count(v), $"count len={len} v={v}");
        Check(IndexOfByte(b, v) == b.AsSpan().IndexOf(v), $"index len={len} v={v}");
    }
}

// ---- Q9: float reassociation ----
float[] f = new float[16];
f[0] = 16777216f;                    // 2^24
for (int k = 1; k < 16; k++) f[k] = 1f;
float scalar = 0f; foreach (float v in f) scalar += v;
Vector256<float> facc = Vector256.Create(f.AsSpan(0, 8)) + Vector256.Create(f.AsSpan(8, 8));
float vec = Vector256.Sum(facc);
double exact = 0; foreach (float v in f) exact += v;
Console.WriteLine($"Q9 scalar={scalar:R} vector={vec:R} exact={exact:R}");
Check(scalar == 16777216f && vec == 16777230f && exact == 16777231.0, "float reassociation values");

// ---- Q10: LoadUnsafe past the end (no exception), and the overlapping-final-load max ----
static int SumBuggy(ReadOnlySpan<int> s)     // reads whole vectors even past s.Length
{
    ref int r = ref MemoryMarshal.GetReference(s);
    var acc = Vector256<int>.Zero;
    for (int i = 0; i < s.Length; i += 8) acc += Vector256.LoadUnsafe(ref r, (nuint)i);
    return Vector256.Sum(acc);
}
int[] backing = Enumerable.Range(1, 16).ToArray();
ReadOnlySpan<int> first13 = backing.AsSpan(0, 13);
int buggy = SumBuggy(first13), correct = SumVector256(first13);
Console.WriteLine($"Q10 buggy={buggy} correct={correct}");
Check(buggy == 136 && correct == 91, "overrun reads the backing array silently");

static int MaxVector(ReadOnlySpan<int> s)
{
    if (s.Length < 8) { int mx = int.MinValue; foreach (int v in s) mx = Math.Max(mx, v); return mx; }
    ref int r = ref MemoryMarshal.GetReference(s);
    var acc = Vector256.LoadUnsafe(ref r);
    int i = 8;
    for (; i <= s.Length - 8; i += 8) acc = Vector256.Max(acc, Vector256.LoadUnsafe(ref r, (nuint)i));
    acc = Vector256.Max(acc, Vector256.LoadUnsafe(ref r, (nuint)(s.Length - 8)));   // overlapping last vector: max is idempotent
    int best = acc[0];
    for (int k = 1; k < 8; k++) best = Math.Max(best, acc[k]);
    return best;
}
for (int len = 1; len <= 100; len++)
{
    int[] a = new int[len];
    for (int k = 0; k < len; k++) a[k] = rng.Next(int.MinValue, int.MaxValue);
    Check(MaxVector(a) == a.Max(), $"max len={len}");
}
Console.WriteLine("ALL CHECKS PASSED");
