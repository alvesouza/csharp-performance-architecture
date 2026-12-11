---
quiz: "Class 10 — SIMD, Hardware Intrinsics and Unsafe Code: concepts"
tags:
  hardware: "SIMD hardware and its upper bounds"
  layers: "The .NET vector layers"
  loops: "Vector loop anatomy, masks and unsafe access"
---

## hardware

Q: What is the core idea of SIMD data-level parallelism?
- Several cores run the same loop on different slices of the array at the same time
- The CPU issues several scalar instructions per cycle from one thread's instruction stream
- The compiler unrolls the loop so each iteration processes several elements in sequence
- One instruction operates on every lane of a vector register, one element per lane
<!-- YW5zOjM= -->
> SIMD raises throughput without raising instruction count: one instruction applies the same operation to all lanes of a vector register, and the lane count is register width divided by element size. Issuing several scalar instructions per cycle is instruction-level parallelism, and running slices on several cores is thread-level parallelism.
> Ref: rules/10_simd-intrinsics.md, Key concepts (SIMD hardware); H&P 6e ch 4 Data-Level Parallelism in Vector, SIMD, and GPU Architectures

Q: An AVX2 loop that sums ints over a 512 MiB array gets far less than the ideal lane-count speedup. What does the roofline model say?
- The loop is compute-bound, so a wider 512-bit vector would recover the missing speedup
- The loop is bandwidth-bound: data streams from DRAM, so lanes beyond what memory feeds idle
- The loop is latency-bound by the vector add, so a single accumulator is the real limit here
- The loop is front-end bound, so the decoder cannot issue vector instructions fast enough
<!-- YW5zOjE= -->
> Attainable FLOP/s is the minimum of peak compute and bandwidth times arithmetic intensity. A plain sum does little work per byte, so with DRAM-sized data the bound is bandwidth and wider vectors stop helping. That is why the lab measures on L2-resident data to see the compute side. Wider vectors cannot help a bandwidth-bound loop.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Upper bounds) and Common pitfalls; H&P 6e ch 4 Data-Level Parallelism in Vector, SIMD, and GPU Architectures

Q: Besides wider 512-bit registers, what does AVX-512 add that AVX2 lacks?
- Eight mask registers, k0 to k7, that predicate an operation lane by lane
- Integer operations on 256-bit registers, which earlier SSE versions lacked
- Scalable vector width, chosen by the hardware rather than fixed by the ISA
- Gather loads, which fetch each lane from a separate address in one instruction
<!-- YW5zOjA= -->
> AVX-512 brings 512-bit ZMM registers plus the mask registers k0-k7 for per-lane predication. 256-bit integer operations and gathers are what AVX2 added over AVX, and scalable width describes Arm's SVE, not an x86 extension.
> Ref: rules/10_simd-intrinsics.md, Key concepts (SIMD hardware); Kusswurm 2e ch 12 (AVX-512)

## layers

Q: On a machine where Avx512F.IsSupported is true, Vector512.IsHardwareAccelerated reports false. Why, and what follows for your code?
- The JIT failed to detect the CPU, so the code should force 512-bit vectors with an env var
- AVX-512 is only for floats, so integer kernels must fall back to 256-bit vectors on that CPU
- The runtime may prefer 256-bit vectors to avoid clock drops; check the flag and measure both
- Vector512 needs an Arm64 core, so on x64 the code should call the Avx512F intrinsics directly
<!-- YW5zOjI= -->
> On some Intel server cores, sustained heavy 512-bit work lowers the clock (frequency licences), so the runtime may prefer 256-bit vectors even when AVX-512 exists. Code should branch on IsHardwareAccelerated for the width it wants and measure 256 against 512 on the target CPU. The CPU was detected correctly: IsSupported is true.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Frequency licences); Kusswurm 2e ch 12 (AVX-512)

Q: Does RyuJIT turn an ordinary scalar for-loop over an array into SIMD code?
- Yes: at tier1 it vectorizes any loop whose body has no calls or branches in it
- No: vectorization in .NET is explicit, written by you or inside the BCL methods
- Yes: but only when the array length is a constant known when the JIT compiles
- No: but ReadyToRun precompilation vectorizes such loops when the app is published
<!-- YW5zOjE= -->
> Unlike C++ compilers, RyuJIT does not auto-vectorize loops. SIMD in .NET comes from your own Vector128/256/512 or intrinsic code, or from BCL methods that are already vectorized. That is why calling the BCL first pays off.
> Ref: rules/10_simd-intrinsics.md, Key concepts (RyuJIT does not auto-vectorize loops); Kusswurm 2e ch 15 (Optimization Strategies and Techniques)

Q: You need the dot product of two float spans. Which layer does the class say to reach for first?
- Avx2 intrinsics, since ISA-specific code is always the fastest available path
- Vector<T>, since its width is fixed at compile time and portable across CPUs
- A hand-written Vector256 loop, since the BCL has no vectorized numeric helpers
- TensorPrimitives.Dot, since BCL and TensorPrimitives code is already vectorized
<!-- YW5zOjM= -->
> The layering is BCL / TensorPrimitives first, then Vector<T>, then fixed-width Vector128/256/512, then ISA intrinsics only for instructions with no portable form. Hand-written intrinsics are not automatically faster; re-implementing a vectorized BCL method often ends slower. Vector<T>'s width is chosen when the JIT runs, not at compile time.
> Ref: rules/10_simd-intrinsics.md, Key concepts (The .NET layers) and Common pitfalls; Kusswurm 2e ch 15 (Optimization Strategies and Techniques)

## loops

Q: Why does a vectorized sum loop often keep two to four independent vector accumulators?
- To keep the partial sums in separate cache lines and avoid false sharing between lanes
- To let the JIT drop the bounds checks, which it removes only for multiple accumulators
- To hide the vector add's latency, which would otherwise limit the loop more than throughput
- To give each accumulator its own tail, so no scalar loop is needed after the main loop
<!-- YW5zOjI= -->
> With one accumulator every add depends on the previous one, so the add's latency, not its throughput, sets the pace. Independent accumulators let several adds be in flight at once; they are combined in a single horizontal reduction at the end. Lanes of one register do not cause false sharing; that is a multi-core effect.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Loop anatomy) and Common pitfalls; Kusswurm 2e ch 15 (Optimization Strategies and Techniques)

Q: Why is a vectorized int sum identical to the scalar one, while a vectorized float sum may differ?
- Integer adds wrap the same way in any order, but reordering float adds changes rounding
- Integer lanes are processed in order, but float lanes are summed in a random order
- Integer vectors are 128 bits wide, but float vectors are 256 bits and lose precision
- Integer sums use saturating adds, but float sums flush tiny values to zero in vectors
<!-- YW5zOjA= -->
> Integer addition wraps identically in every lane, so regrouping it gives the same unchecked result. Floating-point addition is not associative: the vector loop adds in a different grouping, so the last bits can differ. Document a tolerance and never compare with ==. The order is deterministic, just different from the scalar one.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Loop anatomy) and Common pitfalls; H&P 6e ch 4 Data-Level Parallelism in Vector, SIMD, and GPU Architectures

Q: A kernel uses Avx2 intrinsics directly. What must surround that code, according to the class?
- A try/catch for PlatformNotSupportedException, which the JIT turns into a cheap branch
- A check of Vector<T>.Count equal to eight, which proves the machine supports AVX2
- A fixed block pinning the inputs, which is what makes Avx2 calls legal at run time
- An Avx2.IsSupported guard with a fallback, which the JIT folds into a constant
<!-- YW5zOjM= -->
> Without a fallback, Avx2 code throws PlatformNotSupportedException on Arm64 and on older x64. Guard it with IsSupported; the JIT treats the check as a constant and deletes the dead branch. Vector<T>.Count varies by machine and configuration, so it proves nothing about AVX2. Test fallbacks with DOTNET_EnableAVX2=0.
> Ref: rules/10_simd-intrinsics.md, Key concepts (The .NET layers) and Common pitfalls; Kusswurm 2e ch 8 (AVX2)

Q: What does Vector256.LoadUnsafe give up compared with loading through span indexing, and which bug becomes silent?
- Bounds checks; a read past the end gives a wrong answer or an access violation, not an exception
- Alignment checks; a load that splits two cache lines now throws instead of running a bit slower
- GC tracking; the array may move during the load, so the loop reads stale data with no exception
- Type checks; a span of bytes can be read as ints, so values come out with the wrong endianness
<!-- YW5zOjA= -->
> LoadUnsafe(ref T, offset) skips bounds checks, so a missing or wrong tail reads past the end: undefined behaviour, a wrong result or an access violation, never an IndexOutOfRangeException. The GC still tracks the ref, so the data cannot move out from under it, and unaligned loads are legal on modern cores, only slower when they split a line.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Memory access, Unsafe code) and Common pitfalls; Hejlsberg 4e ch 18 Unsafe Code
