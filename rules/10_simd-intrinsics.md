# Unit 10 - SIMD, hardware intrinsics and unsafe code

> **Class** - 10 (deck: Aula/class-10/class-10-simd-intrinsics.pdf; lab: Labs/lab-10-simd-intrinsics/)
> **Main book** - H&P 6e ch 4 Data-Level Parallelism in Vector, SIMD, and GPU Architectures; Kusswurm 2e ch 4 (AVX), ch 8 (AVX2), ch 12 (AVX-512), ch 15 (Optimization Strategies and Techniques)
> **Other refs** - Fog *Optimizing software in C++* §13 Using vector operations, §14 Making critical code in multiple versions for different instruction sets; Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 9 (§9.4 Vectorization, §9.5 Compiler Intrinsics); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 7 (CPU-Bound Benchmarks, section Intrinsics); Fog *Optimizing subroutines in assembly language* §13 Vector programming; Hejlsberg 4e ch 18 Unsafe Code; Watson 2e ch 6 Using the .NET Framework (SIMD section); MS Learn *Use SIMD-accelerated numeric types* <https://learn.microsoft.com/en-us/dotnet/standard/simd>; dotnet/runtime *vectorization guidelines* <https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/vectorization-guidelines.md>; BOTR `vectors-and-intrinsics.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>
> **Model course** - MIT 6.172 L1 (Intro & Matrix Multiplication: vectorized matmul); Cornell CS 3410 wk 15 (parallel programming with maps & reductions)

---

## Learning goals

- Explain data-level parallelism: lanes, vector registers, masks, and why a vector unit raises throughput without raising instruction count.
- Pick the right .NET layer: vectorized BCL / `TensorPrimitives` → `Vector<T>` → `Vector128/256/512<T>` → ISA-specific intrinsics (`Avx2`, `Avx512F`, `AdvSimd`).
- Write a vector loop with a correct scalar tail, independent accumulators and a single horizontal reduction.
- Use `Unsafe`, `MemoryMarshal`, pointers and `fixed` safely, and know which checks you are giving up.
- Predict whether a kernel is compute-bound or memory-bound (roofline) before vectorizing it.

## Key concepts

**SIMD hardware (H&P ch 4; Kusswurm ch 4, 8, 12).** One instruction operates on all lanes of a vector register. x86-64: SSE/SSE4 (128-bit XMM), AVX/AVX2 (256-bit YMM; AVX2 adds 256-bit integer ops and gathers), AVX-512 (512-bit ZMM plus eight mask registers `k0`-`k7` for per-lane predication). Arm64: AdvSimd/NEON (128-bit); SVE has scalable width (exposed as experimental APIs in recent .NET). Lanes per vector $= \text{width} / \text{element size}$: a 256-bit register holds 8 `int`, 4 `double`, 32 `byte`.

**Upper bounds.** Ideal speedup is the lane count, reached only when the loop is compute-bound and the data is in L1/L2. When the data streams from DRAM, the bound is bandwidth: time $\ge$ bytes moved / sustained bandwidth, and wider vectors stop helping (H&P ch 4, roofline model: attainable FLOP/s $= \min(\text{peak FLOP/s},\ \text{bandwidth} \times \text{arithmetic intensity})$). Measure lab kernels on L2-resident data to see the compute side.

**Frequency licences.** On some Intel server cores, sustained heavy 512-bit (and on older parts, heavy 256-bit FP) work lowers the core clock; newer cores largely removed the penalty. This is why the runtime may prefer 256-bit vectors on AVX-512 hardware: `Avx512F.IsSupported` can be true while `Vector512.IsHardwareAccelerated` reports false (see MS Learn SIMD; `DOTNET_PreferredVectorBitWidth`). Measure 256 vs 512 on your CPU.

**The .NET layers.**
- *BCL*: `span.IndexOf`, `IndexOfAny`, `SequenceEqual`, `Count`, `SearchValues<T>`, `Ascii`, `Encoding.UTF8`, LINQ `Sum`/`Max` over arrays are already vectorized. Use them first.
- *`TensorPrimitives`* (System.Numerics.Tensors package): `Sum`, `Dot`, `Max`, `CosineSimilarity`, element-wise ops over spans, with generic overloads in recent package versions.
- *`Vector<T>`*: width chosen when the JIT runs (`Vector<T>.Count`), portable, but its size is not a compile-time constant and it does not use 512 bits by default.
- *`Vector128/256/512<T>`*: fixed width, cross-platform operators (`+`, `&`, `Equals`, `ExtractMostSignificantBits`, `Shuffle`, `Sum`), plus `IsHardwareAccelerated`. This is the main tool.
- *ISA intrinsics*: `Avx2.MultiplyAddAdjacent`, `Avx512F.TernaryLogic`, `AdvSimd.Arm64.AddAcross`... for instructions with no portable form. Guard with `IsSupported`; the JIT treats it as a constant and deletes dead branches.

**RyuJIT does not auto-vectorize loops.** Unlike C++ compilers, it will not turn a scalar loop into SIMD. Vectorization is explicit (your code or the BCL's).

**Loop anatomy.** (1) Check `IsHardwareAccelerated` and length; (2) main loop over full vectors, often with 2-4 independent accumulators to hide add latency (unit 04); (3) horizontal reduction once (`Vector256.Sum`); (4) scalar tail, or one overlapping final vector load when the operation is idempotent (`Max`, `Any`). Integer sums wrap identically in every lane, so the vector result equals the unchecked scalar sum. **Floating-point** reassociation changes rounding: a vector `float` sum differs from the scalar one in the last bits; document the tolerance.

**Comparisons and masks.** `Vector256.Equals(a, b)` yields all-ones lanes where equal; `ExtractMostSignificantBits` packs one bit per lane into a `uint`, and `BitOperations.PopCount` / `TrailingZeroCount` turn it into a count or an index. Branch-free selection: `Vector256.ConditionalSelect(mask, a, b)`.

**Memory access.** `Vector256.LoadUnsafe(ref T, nuint offset)` loads without bounds checks; unaligned loads are fine on modern cores, but a load that splits two cache lines costs more, so large kernels sometimes peel to an aligned start. Non-temporal stores bypass the cache for write-once streams.

**Unsafe code (Hejlsberg ch 18).** `unsafe` + `AllowUnsafeBlocks`; pointers, `fixed` pins a managed array for the block (short pins only, unit 09), `stackalloc`, fixed-size buffers in structs (`fixed byte buf[16]`; C# 12 `[InlineArray]` is the safe alternative). `Unsafe.Add`, `Unsafe.As`, `MemoryMarshal.GetReference`, `MemoryMarshal.Cast` remove checks without pointers: the GC still tracks `ref`s, but out-of-range access is now undefined behaviour, not an exception.

## Common pitfalls

- Benchmarking SIMD on DRAM-sized data and concluding "SIMD does not help": the loop was bandwidth-bound.
- One accumulator: the vector add's latency, not its throughput, becomes the limit.
- Forgetting the tail, or reading past the end with `LoadUnsafe` (no exception, wrong answer or access violation).
- Comparing vector `float` results to scalar ones with `==`.
- Writing `Avx2` code with no fallback: crashes with `PlatformNotSupportedException` on Arm64 and on old x64.
- Re-implementing `IndexOf`/`Count`/`SequenceEqual` by hand and ending slower than the BCL.
- Using `Vector<T>` and assuming `Count == 8` for `int`; it varies by machine and config.
- `fixed`-pinning inside a hot loop instead of once around it; or long pins that fragment the heap.
- Testing on one ISA only. Use `DOTNET_EnableAVX2=0` / `DOTNET_EnableAVX512F=0` to exercise the fallbacks.

## Code patterns

`Vector256` integer sum, two accumulators, no bounds checks, scalar tail:

```csharp
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Intrinsics;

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
```

Count occurrences of a byte with a compare mask and popcount:

```csharp
using System.Numerics;

static int CountByte(ReadOnlySpan<byte> data, byte value)
{
    int i = 0, count = 0;
    if (Vector256.IsHardwareAccelerated)
    {
        Vector256<byte> target = Vector256.Create(value);
        for (; i <= data.Length - Vector256<byte>.Count; i += Vector256<byte>.Count)
        {
            uint mask = Vector256.Equals(Vector256.Create(data[i..]), target).ExtractMostSignificantBits();
            count += BitOperations.PopCount(mask);
        }
    }
    for (; i < data.Length; i++) count += data[i] == value ? 1 : 0;
    return count;   // reference answer: data.Count(value)
}
```

ISA dispatch shape (the JIT folds `IsSupported` to a constant):

```csharp
using System.Runtime.Intrinsics.Arm;
using System.Runtime.Intrinsics.X86;

if (Vector512.IsHardwareAccelerated)      { /* Vector512<T> path */ }
else if (Avx2.IsSupported)                { /* Vector256<T> / Avx2-only instructions */ }
else if (AdvSimd.IsSupported)             { /* Vector128<T> / AdvSimd path on Arm64 */ }
else                                      { /* scalar path: always present, always tested */ }
```

Library first, pointers last:

```csharp
float total = System.Numerics.Tensors.TensorPrimitives.Sum(values);   // values: ReadOnlySpan<float>; NuGet: System.Numerics.Tensors
int hits = bytes.AsSpan().Count((byte)'\n');                                   // vectorized BCL

static unsafe float SumPinned(float[] a)
{
    fixed (float* p = a)                       // one short pin around the whole loop
    {
        float s = 0;
        for (int i = 0; i < a.Length; i++) s += p[i];
        return s;
    }
}
```

Check the generated code with `[DisassemblyDiagnoser]` and look for `vpaddd ymm`/`zmm` (x64) or `add v.4s` (Arm64) in the hot loop.

## Self-check questions

1. A loop sums `int` over a 512 MiB array; AVX2 gives far less than 8x. Use the roofline to explain why, and say which data size the lab uses instead.
2. Why does a vector sum need two or more accumulators, and how many follow from the add's latency and throughput?
3. When can `Avx512F.IsSupported` be true while `Vector512.IsHardwareAccelerated` is false, and what should your code check?
4. Why is a vectorized `int` sum bit-identical to the scalar one while a `float` sum is not?
5. Describe two ways to handle the tail of a vector loop and when each is valid.
6. What does `Vector256.LoadUnsafe` give up compared with indexing a span, and what bug becomes silent?
7. Turn a `Vector256<byte>` equality result into (a) a match count and (b) the index of the first match.
8. When should you stop at `TensorPrimitives` or a BCL method instead of writing intrinsics?
