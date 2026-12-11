// L02 Questions 7-10 (original exercises). Run: dotnet run -c Release
#pragma warning disable CS1718 // NaN == NaN is the point of Question 10
// Disassembly of Question 9: $env:DOTNET_JitDisasm="PopIntrinsic"; dotnet run -c Release
using System.Globalization;
using System.Numerics;
using System.Runtime.CompilerServices;

CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;

// ---- Q6 (C# side note): out-of-range float -> int conversion
float fmax = int.MaxValue; double dbig = 1e40;
int odd = 16_777_217; float fodd = odd;
Console.WriteLine($"Q6 (int)(float)16777217={(int)fodd}  (int)(float)int.MaxValue={(int)fmax}  (int)1e40={(int)dbig}  (float)1e40={(float)dbig}");

// ---- Q7: shifts, wrap-around, checked
int a = int.MaxValue, n = 33, m = -1, neg = -16;
sbyte s = -128;
Console.WriteLine($"Q7 a+1={a + 1}  1<<n={1 << n}  -16>>2={neg >> 2}  -16>>>2={neg >>> 2}  (uint)m={(uint)m}  (sbyte)(s*-1)={(sbyte)(s * -1)}");
long big = 1L << n;
Console.WriteLine($"Q7 1L<<33={big}  1<<32={1 << (n - 1)}");
try { Console.WriteLine(Math.Abs(int.MinValue)); } catch (OverflowException) { Console.WriteLine("Q7 Math.Abs(int.MinValue) -> OverflowException"); }
try { Console.WriteLine(checked(a + 1)); } catch (OverflowException) { Console.WriteLine("Q7 checked(a+1) -> OverflowException"); }
Console.WriteLine($"Q7 AbsNoBranch(int.MinValue)={AbsNoBranch(int.MinValue)}  AbsNoBranch(-5)={AbsNoBranch(-5)}");

// ---- Q8: one-compare range check, exhaustive on 8 bits (same algebra as 32 bits), random on 32 bits
int bad8 = 0;
for (int lo = -128; lo <= 127; lo++)
    for (int hi = lo; hi <= 127; hi++)
        for (int x = -128; x <= 127; x++)
        {
            bool fast = (byte)(sbyte)(x - lo) <= (byte)(sbyte)(hi - lo);   // 8-bit wrap, then unsigned compare
            if (fast != (lo <= x && x <= hi)) bad8++;
        }
var rng = new Random(2026);
int bad32 = 0;
for (int t = 0; t < 5_000_000; t++)
{
    int lo = rng.Next(int.MinValue, int.MaxValue), hi = rng.Next(lo, int.MaxValue), x = rng.Next(int.MinValue, int.MaxValue);
    if (t % 3 == 0) x = lo + rng.Next(-3, 4);              // stress the borders
    if (InRange(x, lo, hi) != (lo <= x && x <= hi)) bad32++;
}
Console.WriteLine($"Q8 mismatches: 8-bit exhaustive={bad8}, 32-bit random={bad32}");

// ---- Q9: popcount family
ulong[] edge = [0, 1, 0x8000_0000_0000_0000UL, ulong.MaxValue, 0xD6, 0x5555_5555_5555_5555UL];
int mismatch = 0;
foreach (ulong v in edge.Concat(Enumerable.Range(0, 100_000).Select(_ => (ulong)rng.NextInt64() ^ ((ulong)rng.Next() << 40))))
{
    int r = PopIntrinsic(v);
    if (PopNaive(v) != r || PopKernighan(v) != r || PopSwar(v) != r) mismatch++;
}
Console.WriteLine($"Q9 popcount mismatches={mismatch}; pop(0xD6)={PopSwar(0xD6)}; Kernighan iterations (= set bits): 0x8000..={PopKernighan(0x8000_0000_0000_0000UL)}, ulong.MaxValue={PopKernighan(ulong.MaxValue)}");
ulong q = 0xD6;
q -= (q >> 1) & 0x55; Console.Write($"Q9 SWAR(0xD6): step1={Convert.ToString((long)q, 2).PadLeft(8, '0')}");
q = (q & 0x33) + ((q >> 2) & 0x33); Console.Write($" step2={Convert.ToString((long)q, 2).PadLeft(8, '0')}");
q = (q + (q >> 4)) & 0x0F; Console.WriteLine($" step3={q}  Popcnt.X64.IsSupported={System.Runtime.Intrinsics.X86.Popcnt.X64.IsSupported}");
for (int i = 0; i < 200; i++) PopIntrinsic((ulong)i);     // enough calls to reach Tier1

// ---- Q10: IEEE 754
int bits = BitConverter.SingleToInt32Bits(-6.5f);
Console.WriteLine($"Q10 bits(-6.5f)=0x{bits:X8} sign={(bits >>> 31)} exp={(bits >> 23) & 0xFF} frac=0x{bits & 0x7FFFFF:X6}");
float fs = 0; double ds = 0;
for (int i = 0; i < 10_000_000; i++) { fs += 0.1f; ds += 0.1; }
Console.WriteLine($"Q10 float sum={fs:R}  double sum={ds:R}  (exact 1000000)");
double p = 1e20, r2 = -1e20, c = 3.14;
Console.WriteLine($"Q10 (p+r)+c={(p + r2) + c:R}  p+(r+c)={p + (r2 + c):R}");
Console.WriteLine($"Q10 NaN==NaN: {double.NaN == double.NaN}; decimal 0.1m*3==0.3m: {0.1m * 3 == 0.3m}; double 0.1*3==0.3: {0.1 * 3 == 0.3}");

static int AbsNoBranch(int x) { int msk = x >> 31; return (x ^ msk) - msk; }
static bool InRange(int x, int lo, int hi) => (uint)(x - lo) <= (uint)(hi - lo);
static int PopNaive(ulong x) { int c = 0; for (int i = 0; i < 64; i++) c += (int)((x >> i) & 1); return c; }
static int PopKernighan(ulong x) { int c = 0; while (x != 0) { x &= x - 1; c++; } return c; }
static int PopSwar(ulong x)
{
    x -= (x >> 1) & 0x5555_5555_5555_5555UL;
    x = (x & 0x3333_3333_3333_3333UL) + ((x >> 2) & 0x3333_3333_3333_3333UL);
    x = (x + (x >> 4)) & 0x0F0F_0F0F_0F0F_0F0FUL;
    return (int)((x * 0x0101_0101_0101_0101UL) >> 56);
}
[MethodImpl(MethodImplOptions.NoInlining)]
static int PopIntrinsic(ulong x) => BitOperations.PopCount(x);
