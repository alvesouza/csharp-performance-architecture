// L03 Questions 6, 7, 9, 10: methods whose JIT output the answer key quotes. Run (PowerShell):
//   $env:DOTNET_JitDisasm="K:*"; dotnet run -c Release        -> final code of every method of K
//   $env:DOTNET_JitDisasmSummary="1"; dotnet run -c Release  -> every method jitted, with its tier
using System.Diagnostics.CodeAnalysis;
using System.Runtime.CompilerServices;

int[] data = Enumerable.Range(0, 1000).ToArray();
long check = 0;
for (int round = 0; round < 6; round++)          // several rounds with pauses: lets the methods reach Tier1
{
    for (int r = 0; r < 100; r++)
        check += K.F(1, 2, 3, 4, 5) + K.SumLen(data) + K.SumN(data, 1000) + K.SumPairs(data)
               + K.SumSlice(data, 1000) + K.UseGet(data) + K.UseGetThrow(data) + K.Spin(10_000);
    Thread.Sleep(250);
}
Console.WriteLine($"checksum {check}");
Console.WriteLine($"F={K.F(1, 2, 3, 4, 5)} SumLen={K.SumLen(data)} SumN={K.SumN(data, 1000)} SumPairs={K.SumPairs(data)} SumSlice={K.SumSlice(data, 1000)}");

public static class K
{
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static long F(long a, long b, long c, long d, long e) => a + b + c + d + e;

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int SumLen(int[] a) { int s = 0; for (int i = 0; i < a.Length; i++) s += a[i]; return s; }

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int SumN(int[] a, int n) { int s = 0; for (int i = 0; i < n; i++) s += a[i]; return s; }

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int SumPairs(int[] a) { int s = 0; for (int i = 0; i < a.Length - 1; i++) s += a[i] + a[i + 1]; return s; }

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int SumSlice(int[] a, int n)
    {
        ReadOnlySpan<int> s = a.AsSpan(0, n);
        int t = 0;
        for (int i = 0; i < s.Length; i++) t += s[i];
        return t;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static long Spin(int n) { long x = 0; for (int i = 0; i < n; i++) x += i ^ (x >> 3); return x; }

    static int Get(int[] a, int i)
    {
        if ((uint)i >= (uint)a.Length) ThrowIndex();
        return a[i];
    }

    static int GetThrowInline(int[] a, int i)
    {
        if ((uint)i >= (uint)a.Length) throw new ArgumentOutOfRangeException(nameof(i));
        return a[i];
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int UseGet(int[] a) => Get(a, 3) + Get(a, 5);

    [MethodImpl(MethodImplOptions.NoInlining)]
    public static int UseGetThrow(int[] a) => GetThrowInline(a, 3) + GetThrowInline(a, 5);

    [DoesNotReturn]
    static void ThrowIndex() => throw new ArgumentOutOfRangeException("i");
}
