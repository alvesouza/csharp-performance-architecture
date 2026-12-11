// L01 Question 8(b): the corrected benchmark. Smoke test: dotnet run -c Release -- --filter "*SumBench*" --job dry
using BenchmarkDotNet.Attributes;
using BenchmarkDotNet.Running;

BenchmarkSwitcher.FromAssembly(typeof(SumBench).Assembly).Run(args);

[MemoryDiagnoser]
public class SumBench
{
    [Params(1_000, 1_000_000)] public int N;
    private int[] _data = [];

    [GlobalSetup]
    public void Setup()
    {
        var rng = new Random(42);
        _data = new int[N];
        for (int i = 0; i < N; i++) _data[i] = rng.Next(100);
    }

    [Benchmark(Baseline = true)]
    public int Sum()
    {
        int s = 0;
        int[] a = _data;
        for (int i = 0; i < a.Length; i++) s += a[i];
        return s;                       // returned => consumed => not eliminated
    }
}
