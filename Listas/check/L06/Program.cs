// L06 checks (lista-L06-memory-hierarchy.tex). Run: dotnet run -c Release
using System.Diagnostics;
using System.Runtime.CompilerServices;

// Question 9: layout of double[,] (row-major, contiguous), double[][] (one object per row), flat double[].
const int R = 3, C = 5;
var md = new double[R, C];
for (int i = 0; i < R; i++)
    for (int j = 0; j < C; j++)
        Check(Unsafe.ByteOffset(ref md[0, 0], ref md[i, j]) == (i * C + j) * sizeof(double), "T[,] is row-major");
Console.WriteLine($"double[{R},{C}]: offset of [i,j] = (i*{C}+j)*8 for all i,j");

var jag = new double[R][];
for (int i = 0; i < R; i++) jag[i] = new double[C];
long rowGap = (long)Unsafe.ByteOffset(ref jag[0][0], ref jag[1][0]);
Console.WriteLine($"double[][]: byte gap between row 0 and row 1 data = {rowGap} (C*8 = {C * 8}; rows are separate objects with their own header and length)");

// Questions 7 and 9: ijk and ikj compute the same product on the flattened layout.
const int n = 64;
var rng = new Random(1);
double[] a = new double[n * n], b = new double[n * n], c1 = new double[n * n], c2 = new double[n * n];
for (int i = 0; i < n * n; i++) { a[i] = rng.NextDouble(); b[i] = rng.NextDouble(); }
Ijk(a, b, c1, n); Ikj(a, b, c2, n);
double maxDiff = 0;
for (int i = 0; i < n * n; i++) maxDiff = Math.Max(maxDiff, Math.Abs(c1[i] - c2[i]));
Check(maxDiff < 1e-12, "ijk == ikj");
Console.WriteLine($"ijk vs ikj, n={n}: max |difference| = {maxDiff:E2}");
Console.WriteLine("L06 C# checks passed");

static void Ijk(double[] a, double[] b, double[] c, int n)
{
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
        {
            double sum = 0;
            for (int k = 0; k < n; k++) sum += a[i * n + k] * b[k * n + j];
            c[i * n + j] = sum;
        }
}

static void Ikj(double[] a, double[] b, double[] c, int n)
{
    for (int i = 0; i < n; i++)
        for (int k = 0; k < n; k++)
        {
            double r = a[i * n + k];
            Span<double> ci = c.AsSpan(i * n, n);
            ReadOnlySpan<double> bk = b.AsSpan(k * n, n);
            for (int j = 0; j < ci.Length; j++) ci[j] += r * bk[j];
        }
}

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); }
