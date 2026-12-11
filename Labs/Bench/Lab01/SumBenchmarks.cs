using System.Numerics;
using System.Runtime.InteropServices;
using BenchmarkDotNet.Attributes;

namespace Bench.Lab01;

/// <summary>
/// Lab 01 sample: sum an int[] three ways. Report the Ratio column (vs. the array
/// baseline), never the absolute time. N spans L1 to DRAM on a typical desktop CPU;
/// extend it to the full 4 KB to 1 GB sweep in the lab.
/// </summary>
[MemoryDiagnoser]
[DisassemblyDiagnoser(maxDepth: 1)]
public class SumBenchmarks
{
    // Element counts: 4 KB, 256 KB, 4 MB, 64 MB of int data.
    [Params(1_024, 65_536, 1_048_576, 16_777_216)]
    public int N;

    private int[] _data = [];

    [GlobalSetup]
    public void Setup()
    {
        var rng = new Random(42);
        _data = new int[N];
        for (int i = 0; i < _data.Length; i++) _data[i] = rng.Next(-1000, 1000);

        // Cheap correctness gate: every variant must agree before anything is timed.
        int expected = ArrayLoop();
        if (SpanLoop() != expected || VectorT() != expected)
            throw new InvalidOperationException("Sum variants disagree.");
    }

    /// <summary>Plain indexed loop over the array; the JIT removes the bounds check
    /// because the loop condition uses <c>data.Length</c>.</summary>
    [Benchmark(Baseline = true)]
    public int ArrayLoop()
    {
        int[] data = _data;
        int sum = 0;
        for (int i = 0; i < data.Length; i++) sum += data[i];
        return sum;
    }

    /// <summary>Same loop over a <see cref="ReadOnlySpan{T}"/>.</summary>
    [Benchmark]
    public int SpanLoop()
    {
        ReadOnlySpan<int> span = _data;
        int sum = 0;
        for (int i = 0; i < span.Length; i++) sum += span[i];
        return sum;
    }

    /// <summary>
    /// <see cref="Vector{T}"/> accumulation: Vector&lt;int&gt;.Count lanes per add
    /// (8 with AVX2), one horizontal reduction at the end, scalar tail.
    /// </summary>
    [Benchmark]
    public int VectorT()
    {
        ReadOnlySpan<int> span = _data;
        ReadOnlySpan<Vector<int>> vectors = MemoryMarshal.Cast<int, Vector<int>>(span);

        Vector<int> acc = Vector<int>.Zero;
        foreach (Vector<int> v in vectors) acc += v;

        int sum = Vector.Sum(acc);
        for (int i = vectors.Length * Vector<int>.Count; i < span.Length; i++) sum += span[i];
        return sum;
    }
}
