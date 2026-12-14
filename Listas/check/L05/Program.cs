// L05 checks. Run: dotnet run -c Release
// Disassembly (Q8, Q10): $env:DOTNET_TieredCompilation=0; $env:DOTNET_JitDisasm="*Branchy* *BranchFree* *Ternary* *MaxOf* *MapToBucket*"; dotnet run -c Release
using System.Diagnostics.CodeAnalysis;
using System.Runtime.CompilerServices;

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); Console.WriteLine("ok  " + what); }

// Q7: the three variants agree on random and on sorted data
byte[] data = new byte[1 << 20];
new Random(42).NextBytes(data);
long b1 = Branchy(data), b2 = BranchFree(data), b3 = Ternary(data);
Check(b1 == b2 && b2 == b3, $"Q7 random data: Branchy = BranchFree = Ternary = {b1}");
Array.Sort(data);
Check(Branchy(data) == b1 && BranchFree(data) == b1 && Ternary(data) == b1, "Q7 sorted data: same sum");

// Q7: the mask is exact for every byte value ...
bool allBytes = true;
for (int b = 0; b <= 255; b++) allBytes &= ((127 - b) >> 31) == (b >= 128 ? -1 : 0);
Check(allBytes, "Q7 mask (127 - b) >> 31 correct for b in 0..255");
// ... but not for every int: 127 - x overflows for x < 127 - int.MaxValue
int bad = int.MinValue;
int m = unchecked(127 - bad) >> 31;
Console.WriteLine($"x = {bad}: 127 - x wraps to {unchecked(127 - bad)}, mask = {m}");
Check(m == -1 && !(bad >= 128), "Q7 int counterexample: mask says x >= 128 for int.MinValue");
int firstBad = 127 - int.MaxValue - 1;   // largest x whose subtraction overflows
Check((unchecked(127 - firstBad) >> 31) == -1 && (unchecked(127 - (firstBad + 1)) >> 31) == 0, $"Q7 overflow starts at x <= {firstBad}");

// Q9: Parse-in-try and TryParse count the same errors; a throw helper keeps the caller small
string[] inputs = ["12", "x7", "40", "", "-3", "9999999999", "5"];
int errTry = 0, errParse = 0, sumTry = 0, sumParse = 0;
foreach (string s in inputs) { if (int.TryParse(s, out int v)) sumTry += v; else errTry++; }
foreach (string s in inputs) { try { sumParse += int.Parse(s); } catch (FormatException) { errParse++; } catch (OverflowException) { errParse++; } }
Check(errTry == 3 && errParse == 3 && sumTry == 54 && sumParse == 54, "Q9 TryParse and Parse/catch agree: 3 errors, sum 54");
Check(Doubled(21) == 42, "Q9 Doubled(21) == 42");
try { Doubled(-1); Check(false, "Q9 throw"); } catch (ArgumentOutOfRangeException) { Console.WriteLine("ok  Q9 Doubled(-1) throws ArgumentOutOfRangeException"); }
Check(MaxOf(3, 9) == 9 && MaxOf(9, 3) == 9, "Q10 MaxOf");

// Q8 (Bakhvalov 2e, Ch. 10, Q1): the clamped lookup equals the guarded one for every tested input
bool sameMap = true;
for (uint v = 0; v < 100_000; v++) sameMap &= Q8.MapToBucketClamp(v) == Q8.MapToBucketGuard(v);
foreach (uint v in new uint[] { 50, 51, 1000, 1u << 31, uint.MaxValue }) sameMap &= Q8.MapToBucketClamp(v) == -1;
Check(sameMap, "Q8 MapToBucketClamp == MapToBucketGuard on 0..99,999 and -1 out of range");
Console.WriteLine("L05: all checks passed");

[MethodImpl(MethodImplOptions.NoInlining)]
static long Branchy(byte[] d) { long sum = 0; foreach (byte b in d) if (b >= 128) sum += b; return sum; }
[MethodImpl(MethodImplOptions.NoInlining)]
static long BranchFree(byte[] d) { long sum = 0; foreach (byte b in d) { int mask = (127 - b) >> 31; sum += b & mask; } return sum; }
[MethodImpl(MethodImplOptions.NoInlining)]
static long Ternary(byte[] d) { long sum = 0; foreach (byte b in d) sum += b >= 128 ? b : 0; return sum; }
[MethodImpl(MethodImplOptions.NoInlining)]
static int MaxOf(int x, int y) => x > y ? x : y;

static int Doubled(int x)
{
    if (x < 0) ThrowNegative(x);
    return x * 2;
}
[DoesNotReturn] static void ThrowNegative(int x) => throw new ArgumentOutOfRangeException(nameof(x), x, null);

// Q8: Listing 10.1 (right side) in C#, and the branch-free clamp into a 51-entry table.
static class Q8
{
    static ReadOnlySpan<sbyte> Buckets51 => [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
        2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, -1];
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static sbyte MapToBucketGuard(uint v) => v < 50 ? Buckets51[(int)v] : (sbyte)-1;
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static sbyte MapToBucketClamp(uint v) => Buckets51[(int)Math.Min(v, 50u)];
}
