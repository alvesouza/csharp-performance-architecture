---
quiz: "Class 10 — SIMD, Hardware Intrinsics and Unsafe Code: concepts"
tags:
  foundations: "Foundations: the lane bound, exact reductions and accumulators"
  hardware: "SIMD hardware and its upper bounds"
  layers: "The .NET vector layers"
  loops: "Vector loop anatomy, masks and unsafe access"
  empirics: "Reading SIMD benchmarks"
---

## foundations

Q: A loop does $n$ independent element operations. Vectorized with $W$ lanes, it runs $\lfloor n/W \rfloor$ vector operations plus $n \bmod W$ scalar ones. If every instruction costs the same, what is the speedup $S(n)$, and what bounds it?
- $S(n) = n / \lfloor n/W \rfloor$, which equals $W$ for every $n$, since the scalar tail costs nothing next to the vector part
- $S(n) = W \lfloor n/W \rfloor / n$, which is at most 1, since the scalar tail always costs more time than the lanes save
- $S(n) = n / (\lfloor n/W \rfloor + n \bmod W)$, which is at most $W$ and reaches it exactly when $W$ divides $n$
- $S(n) = (n + n \bmod W) / \lfloor n/W \rfloor$, which can exceed $W$, since the tail elements also run in parallel
<!-- YW5zOjI= -->
> Write $n = qW + r$ with $0 \le r < W$: the scalar loop does $n$ operations, the vector one $q + r$. Then $n/(q+r) \le W$ iff $r \le Wr$, with equality only for $r = 0$, and $S(n) \to W$ as $n$ grows. In practice loads, loop overhead, horizontal steps, dependency chains and bandwidth keep it lower; the deck measured $8.1\times$ for an `int` sum with $W = 8$ on L2-resident data.
> Ref: Aula/class-10 deck, "Proposition 1: the lane bound", "Definitions: vector, lane, width"; rules/10_simd-intrinsics.md, Key concepts (Upper bounds); H&P 6e ch 4

Q: Why is a vectorized int sum identical to the scalar one, while a vectorized float sum may differ?
- Integer adds wrap the same way in any order, but reordering float adds changes rounding
- Integer lanes are processed in order, but float lanes are summed in a random order
- Integer vectors are 128 bits wide, but float vectors are 256 bits and lose precision
- Integer sums use saturating adds, but float sums flush tiny values to zero in vectors
<!-- YW5zOjA= -->
> A vector reduction equals the sequential loop for every input iff the operation is associative and commutative on the element type. Wrapping integer addition mod $2^{32}$ is, so the vector sum is bit-identical even on overflow. Float addition rounds at each step and is not associative: the vector loop's 8 partial sums regroup it, so the result can differ (in the deck's example it was closer to the exact sum). Compare with a tolerance, never with ==. Packed adds wrap; saturation is a separate instruction family.
> Ref: Aula/class-10 deck, "Proposition 3: when reassociation is exact", "Worked example 3 (L10 Q9): why a vector float sum differs", "Integer arithmetic: wraparound and saturation"; rules/10_simd-intrinsics.md, Key concepts (Loop anatomy); H&P 6e ch 4

Q: A reduction's add has latency $\lambda$ cycles, and the core can start $\theta$ such adds per cycle. With $k$ independent vector accumulators, what rate does the loop reach, and how many accumulators saturate it?
- $k\theta/\lambda$ adds per cycle, so $k \ge \lambda/\theta$ accumulators are enough to reach the bound
- $\min(\theta, k/\lambda)$ adds per cycle, so at least $k = \lambda\theta$ accumulators reach throughput
- $\min(\theta, k\lambda)$ adds per cycle, so one accumulator always reaches throughput when $\lambda \ge \theta$
- $\theta/k$ adds per cycle, so one accumulator is best, as extra ones split the adder among the chains
<!-- YW5zOjE= -->
> With one accumulator each add waits for the previous result: one add every $\lambda$ cycles. $k$ independent chains interleave, $k$ adds every $\lambda$ cycles, capped by the issue rate $\theta$; saturation at $k = \lambda\theta$ (Little's law). A float add with latency 4 and 2 per cycle needs 8; an int add with latency 1 and 3 per cycle needs 3, but 2 loads per cycle cap the loop, so 2 suffice. Measured: one Vector256 accumulator ratio 0.18, two 0.12.
> Ref: Aula/class-10 deck, "Proposition 4: how many accumulators", "Accumulators: the picture"; rules/10_simd-intrinsics.md, Key concepts (Loop anatomy); Kusswurm 2e ch 15

## hardware

Q: An AVX2 loop that sums ints over a 512 MiB array gets far less than the ideal lane-count speedup. What does the roofline model say?
- The loop is compute-bound, so a wider 512-bit vector would recover the missing speedup
- The loop is bandwidth-bound: data streams from DRAM, so lanes beyond what memory feeds idle
- The loop is latency-bound by the vector add, so a single accumulator is the real limit here
- The loop is front-end bound, so the decoder cannot issue vector instructions fast enough
<!-- YW5zOjE= -->
> Attainable rate is $\min(P_{\text{peak}}, B \cdot I)$. An int sum does one add per 4 bytes ($I = 0.25$ op/B), so with DRAM-sized data the bound is bandwidth and wider vectors stop helping. The deck measured the same code at $8.1\times$ on 64 KiB and only $2.3\times$ on 64 MiB, where one or two accumulators no longer mattered. That is why the lab measures on L2-resident data to see the compute side.
> Ref: Aula/class-10 deck, "Proposition 5: the roofline (H&P 6e §4.3)", "Roofline: the int sum in L1 vs DRAM (L10 Q7d)", "Reading the result with the theory"; rules/10_simd-intrinsics.md, Key concepts (Upper bounds); H&P 6e ch 4

## layers

Q: On a machine where Avx512F.IsSupported is true, Vector512.IsHardwareAccelerated reports false. Why, and what follows for your code?
- The JIT failed to detect the CPU, so the code should force 512-bit vectors with an env var
- AVX-512 is only for floats, so integer kernels must fall back to 256-bit vectors on that CPU
- The runtime may prefer 256-bit vectors to avoid clock drops; check the flag and measure both
- Vector512 needs an Arm64 core, so on x64 the code should call the Avx512F intrinsics directly
<!-- YW5zOjI= -->
> On some Intel server cores, sustained heavy 512-bit work lowers the clock (frequency licences), and `DOTNET_PreferredVectorBitWidth` can also cap the width, so the runtime may prefer 256-bit vectors even when AVX-512 exists. A Vector512 path tests IsHardwareAccelerated, and 256 against 512 is measured on the target CPU (the deck's i7-9750H has no AVX-512 at all). The CPU was detected correctly: IsSupported is true.
> Ref: Aula/class-10 deck, "AVX-512 and Vector512<T>", "Frequency licences", "What this machine accelerates (observed)"; rules/10_simd-intrinsics.md, Key concepts (Frequency licences); Kusswurm 2e ch 12 (AVX-512)

Q: You need the dot product of two float spans. Which layer does the class say to reach for first?
- Avx2 intrinsics, since ISA-specific code is always the fastest available path
- Vector<T>, since its width is fixed at compile time and portable across CPUs
- A hand-written Vector256 loop, since the BCL has no vectorized numeric helpers
- TensorPrimitives.Dot, since BCL and TensorPrimitives code is already vectorized
<!-- YW5zOjM= -->
> RyuJIT does not auto-vectorize, so SIMD in .NET comes from your own vector code or from the BCL's. Climb down only as far as you must: BCL / TensorPrimitives first, then the portable Vector128/256/512 APIs, then ISA intrinsics only for operations they lack. The deck's hand-written byte count ended slower than span.Count; your kernel must beat the library to justify itself. Vector<T>'s width is chosen when the JIT runs, not at compile time.
> Ref: Aula/class-10 deck, "Motivation 1: RyuJIT does not auto-vectorize", "The .NET SIMD API layers", "Use the vectorized BCL first"; rules/10_simd-intrinsics.md, Key concepts (The .NET layers); Kusswurm 2e ch 15

## loops

Q: A kernel uses Avx2 intrinsics directly. What must surround that code, according to the class?
- A try/catch for PlatformNotSupportedException, which the JIT turns into a cheap branch
- A check of Vector<T>.Count equal to eight, which proves the machine supports AVX2
- A fixed block pinning the inputs, which is what makes Avx2 calls legal at run time
- An Avx2.IsSupported guard with a fallback, which the JIT folds into a constant
<!-- YW5zOjM= -->
> Without a fallback, Avx2 code throws PlatformNotSupportedException on Arm64 and on older x64. Guard it with IsSupported; the JIT treats the check as a constant and deletes the dead branch (the deck's Sum512 listing kept only the scalar loop). Vector<T>.Count varies by machine and configuration (4 on the deck's machine with AVX2 disabled), so it proves nothing. Test fallbacks with DOTNET_EnableAVX2=0.
> Ref: Aula/class-10 deck, "Hardware intrinsics: guarded, with a fallback", "Guards are JIT-time constants (this machine)", "Pitfalls 1: guards, tails, bounds"; rules/10_simd-intrinsics.md, Key concepts (The .NET layers) and Common pitfalls; Kusswurm 2e ch 8 (AVX2)

Q: What does Vector256.LoadUnsafe give up compared with loading through span indexing, and which bug becomes silent?
- Bounds checks; a read past the end gives a wrong answer or an access violation, not an exception
- Alignment checks; a load that splits two cache lines now throws instead of running a bit slower
- GC tracking; the array may move during the load, so the loop reads stale data with no exception
- Type checks; a span of bytes can be read as ints, so values come out with the wrong endianness
<!-- YW5zOjA= -->
> LoadUnsafe(ref T, offset) skips bounds checks, so a loop bound of `i < n` instead of `i <= n - W`, or a missing tail, reads past the end. In the deck's example a 13-element span inside a 16-element array summed to 136 instead of 91, with no exception; at a page end it would be an access violation. The GC still tracks the ref, and unaligned loads are legal, only slower when they split a line.
> Ref: Aula/class-10 deck, "Worked example 4 (L10 Q10): what LoadUnsafe gives up — problem", "Worked example 4: steps"; rules/10_simd-intrinsics.md, Key concepts (Memory access, Unsafe code); Hejlsberg 4e ch 18 Unsafe Code

Q: A kernel finds a byte value with `Vector256.Equals(block, Vector256.Create(target))`, then `ExtractMostSignificantBits`, then `BitOperations` calls. What does each step produce?
- Equals gives one bool per vector; ExtractMostSignificantBits gives the first match index; PopCount counts matching vectors
- Equals gives each lane's difference from target; ExtractMostSignificantBits gives each sign; TrailingZeroCount, the smallest gap
- Equals sets matching lanes to all ones; ExtractMostSignificantBits puts lane k's top bit in bit k; PopCount counts, TrailingZeroCount locates
- Equals sets matching lanes to one; ExtractMostSignificantBits copies lanes into a byte array; PopCount locates, LeadingZeroCount counts
<!-- YW5zOjI= -->
> A comparison yields a mask vector (all-ones or all-zeros lanes); ExtractMostSignificantBits packs it into a `uint`, one bit per lane, so PopCount is the number of matches and TrailingZeroCount the first matching lane. For "the quick brown fox jumps over t" and 'o', the mask is 0x04021000, count 3, first index 12. Each call is one instruction on x64: `vpcmpeqb`, `vpmovmskb`, `popcnt`.
> Ref: Aula/class-10 deck, "Masks and predication", "Worked example 2 (L10 Q8): mask → count and index", "Worked example 2: the compare-mask loop in machine code"; rules/10_simd-intrinsics.md, Key concepts (Comparisons and masks); Kusswurm 2e ch 8

## empirics

Q: On 256 KiB of bytes, BenchmarkDotNet reports a hand-written Vector256 byte count at 12.45 ± 1.92 µs and span.Count at 10.68 ± 1.37 µs (Mean ± Error, where Error is half the 99.9% confidence interval). What may the report claim?
- That span.Count is about 14% faster, a difference significant at the 99.9% confidence level
- Only that the two are within about 20% of each other, since their confidence intervals overlap
- That the hand-written kernel is faster in practice, since a larger Error means more spare headroom
- That neither result counts, since an Error above 10% of the Mean voids a BenchmarkDotNet comparison
<!-- YW5zOjE= -->
> The intervals are roughly [10.5, 14.4] and [9.3, 12.1] µs: they overlap, so no difference has been shown, only that the kernel is within the lab's 20% bar. Two methods differ convincingly only when their intervals do not overlap, and a 5% gap should survive a repeated run on another day. Report the same-run Ratio, since the laptop's clock varies; a large Error is a reason to rerun, not a verdict either way.
> Ref: Aula/class-10 deck, "Statistics: what the columns mean and how to compare", "Use the vectorized BCL first", "Threats to validity in SIMD benchmarks"; rules/10_simd-intrinsics.md, Common pitfalls
