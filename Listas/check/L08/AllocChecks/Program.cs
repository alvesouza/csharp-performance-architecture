// L08 checks: object sizes / LOH threshold (Q9), ArrayPool length bug (Q10),
// allocation-free parsing (Q11). Run: dotnet run -c Release
using System.Buffers;

static long Alloc(Func<object> f)
{
    f(); // warm up (JIT, first-call allocations)
    long before = GC.GetAllocatedBytesForCurrentThread();
    object o = f();
    long after = GC.GetAllocatedBytesForCurrentThread();
    GC.KeepAlive(o);
    return after - before;
}

// ---------- Q9: object sizes and the LOH threshold ----------
Console.WriteLine("Q9 object sizes (bytes allocated per object)");
var sizes = new (string, Func<object>)[]
{
    ("new object()", () => new object()),
    ("new OneInt()", () => new OneInt()),
    ("new TwoLongs()", () => new TwoLongs()),
    ("new byte[0]", () => new byte[0]),
    ("new byte[1]", () => new byte[1]),
    ("new byte[8]", () => new byte[8]),
    ("new byte[9]", () => new byte[9]),
    ("new int[10]", () => new int[10]),
    ("new long[10]", () => new long[10]),
    ("new string('x', 10)", () => new string('x', 10)),
};
foreach (var (name, f) in sizes) Console.WriteLine($"  {name,-22} {Alloc(f),6}");

static int Gen(byte[] a) => GC.GetGeneration(a);
foreach (int n in new[] { 84_975, 84_976, 84_977, 85_000 })
    Console.WriteLine($"  byte[{n}] -> generation {Gen(new byte[n])} right after allocation");
foreach (int n in new[] { 10_621, 10_622 })   // long[]: 24 + 8n vs 85,000
    Console.WriteLine($"  long[{n}] -> generation {GC.GetGeneration(new long[n])} right after allocation");

// ---------- Q10: ArrayPool returns at least the requested length ----------
Console.WriteLine("Q10 ArrayPool");
byte[] first = ArrayPool<byte>.Shared.Rent(1000);
Console.WriteLine($"  Rent(1000).Length = {first.Length}");
first.AsSpan().Fill(0xFF);                     // previous renter leaves garbage behind
ArrayPool<byte>.Shared.Return(first);
byte[] buf = ArrayPool<byte>.Shared.Rent(1000);
Console.WriteLine($"  same array handed back: {ReferenceEquals(first, buf)}");
for (int i = 0; i < 1000; i++) buf[i] = 1;     // caller writes exactly 1000 bytes
int buggy = 0; foreach (byte b in buf) buggy += b;              // uses buf.Length
int fixedSum = 0; foreach (byte b in buf.AsSpan(0, 1000)) fixedSum += b;  // slices to n
Console.WriteLine($"  sum over buf.Length = {buggy}, sum over [0,1000) = {fixedSum}");
ArrayPool<byte>.Shared.Return(buf);

// ---------- Q11: parse "a,b,c" lines without allocating ----------
Console.WriteLine("Q11 parsing");
string line = " 12, -7,300 ,4,  5";
static long SumSplit(string s)
{
    long sum = 0;
    foreach (string part in s.Split(',')) sum += int.Parse(part.Trim());
    return sum;
}
static long SumSpan(ReadOnlySpan<char> s)
{
    long sum = 0;
    foreach (Range r in s.Split(','))
        sum += int.Parse(s[r].Trim());
    return sum;
}
for (int w = 0; w < 1000; w++) { SumSplit(line); SumSpan(line); } // tier up
long a0 = GC.GetAllocatedBytesForCurrentThread();
long r1 = 0; for (int k = 0; k < 1000; k++) r1 += SumSplit(line);
long a1 = GC.GetAllocatedBytesForCurrentThread();
long r2 = 0; for (int k = 0; k < 1000; k++) r2 += SumSpan(line);
long a2 = GC.GetAllocatedBytesForCurrentThread();
Console.WriteLine($"  results {r1 / 1000} {r2 / 1000}");
Console.WriteLine($"  Split version: {(a1 - a0) / 1000.0} B/line; span version: {(a2 - a1) / 1000.0} B/line");

// FormatValues from rules/08 (stack buffer with pooled fallback)
static int FormatValues(ReadOnlySpan<int> values, Span<char> destination)
{
    const int StackLimit = 256;
    char[]? rented = null;
    Span<char> scratch = values.Length * 12 <= StackLimit
        ? stackalloc char[StackLimit]
        : (rented = ArrayPool<char>.Shared.Rent(values.Length * 12));
    try
    {
        int written = 0;
        foreach (int v in values)
        {
            v.TryFormat(scratch[written..], out int n);
            written += n;
            scratch[written++] = ',';
        }
        scratch[..written].CopyTo(destination);
        return written;
    }
    finally
    {
        if (rented is not null) ArrayPool<char>.Shared.Return(rented);
    }
}
int[] small = { 1, -22, 333 };
int[] big = Enumerable.Range(-50, 100).ToArray();   // 100*12 = 1200 > 256 -> pool
char[] dest = new char[2048];
FormatValues(small, dest); FormatValues(big, dest);   // warm up (pool buckets created)
long b0 = GC.GetAllocatedBytesForCurrentThread();
int w1 = FormatValues(small, dest);
long b1 = GC.GetAllocatedBytesForCurrentThread();
string smallText = new string(dest, 0, w1);
long b1b = GC.GetAllocatedBytesForCurrentThread();
int w2 = FormatValues(big, dest);
long b2 = GC.GetAllocatedBytesForCurrentThread();
Console.WriteLine($"  FormatValues small: \"{smallText}\" alloc {b1 - b0} B");
Console.WriteLine($"  FormatValues big: {w2} chars, alloc {b2 - b1b} B");

// Deterministic facts the answer key relies on (timings are never asserted).
Check(Alloc(() => new object()) == 24 && Alloc(() => new byte[1]) == 32 && Alloc(() => new long[10]) == 104, "sizes");
Check(GC.GetGeneration(new byte[84_975]) == 0 && GC.GetGeneration(new byte[84_976]) == 2, "LOH threshold");
Check(fixedSum == 1000 && buggy == 1000 + 24 * 255, "ArrayPool");
Check(r1 == r2 && a1 - a0 == 336_000 && a2 - a1 == 0, "parsing");
Check(smallText == "1,-22,333," && b1 - b0 == 0 && b2 - b1b == 0, "FormatValues");
Console.WriteLine("ALL CHECKS PASSED");
static void Check(bool ok, string what) { if (!ok) throw new Exception("check failed: " + what); }

sealed class OneInt { public int X = 1; }
sealed class TwoLongs { public long A = 1, B = 2; }
