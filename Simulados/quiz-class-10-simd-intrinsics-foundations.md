---
quiz: "Class 10 — SIMD, Hardware Intrinsics and Unsafe Code: foundations"
tags:
  foundations: "Foundations: lanes, vertical work and one horizontal step"
  formal-setup: "The cost model: roofline and the vector width model"
  conditions: "When a vector loop, its tail and its loads are correct"
  assumptions: "Assumptions behind the vector loop and what each buys"
  formal-results: "Stating the dependence test and the reduction guarantee"
  empirics: "Measuring it: disassembly, ISA switches and fallbacks"
---

## foundations

Q: A SIMD reduction over $n$ elements uses vector registers of $W$ lanes. Which description of how vertical and horizontal operations divide the work is the one the course prescribes?
- Each iteration does $W$ vertical adds and then one horizontal sum, so the running total stays a scalar and the tail stays simple
- The loop relies on horizontal operations, since summing the lanes inside one register is the step SIMD hardware does fastest
- The data is first shuffled so that each lane holds a contiguous block, after which a scalar loop adds up the lanes one by one
- The loop keeps $W$ partial sums in one register using vertical adds, then does a single horizontal sum after the loop ends
<!-- YW5zOjM= -->
> Vertical (lane-wise) operations such as add, compare and min/max are what SIMD does well; horizontal ones (sum of lanes, cross-lane shuffles) are slower. A reduction therefore carries $W$ partial sums in a register through the loop and pays for one horizontal sum at the end. Putting `Vector256.Sum` inside the loop adds a slow cross-lane step to every iteration and chains each iteration through a scalar.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Loop anatomy); Aula/class-10 deck, "Vertical work, one horizontal step"; H&P 6e ch 4

Q: A vector register is $w$ bits wide and each element takes $e$ bytes, so the register holds $W$ lanes. Which statement of $W$ and of the speed-up it bounds is correct?
- $W = w/e$, and the speed-up over scalar code equals $W$ for every loop, because the instruction count falls by a factor $W$
- $W = w/(8e)$, and $W$ is the ideal speed-up, reached only for compute-bound loops whose data sits in L1 or L2
- $W = w/(8e)$, and $W$ is a lower bound on the speed-up, since wider registers also raise the bandwidth from DRAM
- $W = 8e/w$, and the ideal speed-up is $W^2$, because both the loads and the adds are done $W$ elements at a time
<!-- YW5zOjE= -->
> Lanes are width over element size: a 256-bit register holds 8 `int` or 4 `double`. One instruction then does $W$ operations, so $W$ is the ideal gain, but only while the loop is limited by compute; the tail, the horizontal step and above all the memory system cut it down. Wider registers do nothing for DRAM bandwidth, which is why the gain is an upper bound, not a floor.
> Ref: rules/10_simd-intrinsics.md, Key concepts (SIMD hardware; Upper bounds); Aula/class-10 deck, "Definitions: vector, lane, width", "Registers and ISAs", "Proposition 1: the lane bound"; H&P 6e ch 4

## formal-setup

Q: The roofline bound gives the attainable rate from the arithmetic intensity $I$ (operations per byte moved), the compute peak $P_{\text{peak}}$ and a bandwidth $B$. Which form, with $B$ correctly identified, does the course use?
- rate $\le \max(P_{\text{peak}}, I \cdot B)$, with $B$ the L1 bandwidth, since vector loads are always served out of L1
- rate $\le \min(P_{\text{peak}}, I / B)$, with $B$ the DRAM bandwidth, whatever level the working set actually fits in
- rate $\le \min(P_{\text{peak}}, I \cdot B)$, with $B$ the bandwidth of the memory level the data actually comes from
- rate $\le P_{\text{peak}} \cdot I \cdot B$, with $B$ the bus width in bytes, since all three factors raise the throughput
<!-- YW5zOjI= -->
> The rate is capped by whichever is smaller: what the core can compute, or what the memory level feeding it can deliver times the work done per byte. $B$ belongs to the level the data streams from (L2 in the lab, DRAM for a 1 GiB array), which is why the same kernel can be compute-bound in one sweep and bandwidth-bound in another. An `int` sum does 1 add per 4 B, so $I = 0.25$ op/B: low.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Upper bounds); Aula/class-10 deck, "Proposition 5: the roofline (H&P 6e §4.3)", "Roofline: the int sum in L1 vs DRAM (L10 Q7d)"; H&P 6e ch 4

Q: The course contrasts `Vector<T>` with the fixed-width `Vector256<T>`. Which statement of the width model of `Vector<T>` is correct?
- Its `Count` is chosen when the JIT runs on the machine, is no compile-time constant, and avoids 512 bits by default
- Its `Count` is fixed by the C# compiler at build time, so a binary built on an AVX2 machine always runs with 8 `int` lanes
- It always takes the widest register the CPU offers, so on AVX-512 hardware it holds 16 `int` lanes by default
- It has the same width as `Vector128<T>` on every machine, so the two types differ only in the set of operators they offer
<!-- YW5zOjA= -->
> `Vector<T>` is portable because its width is the runtime's choice for the machine it runs on: the code cannot assume `Count == 8` for `int`, and it does not go to 512 bits by default. `Vector128/256/512<T>` fix the width in the type and report via `IsHardwareAccelerated` whether the hardware runs it natively. The C# compiler never sees the target CPU, so it cannot fix the width.
> Ref: rules/10_simd-intrinsics.md, Key concepts (The .NET layers); Aula/class-10 deck, "The .NET SIMD API layers", "What this machine accelerates (observed)"

## conditions

Q: A vector loop over $n$ elements with $W$ lanes leaves $n \bmod W$ elements over. Instead of a scalar tail, one may reload the last $W$ elements with one load that overlaps the main loop. When is that valid?
- Whenever $n \ge W$, for every reduction, since the elements read twice by the overlap are cancelled by the horizontal sum
- Only when the span start is aligned to $W$ elements, because an overlap from an unaligned start reads past the span end
- Only for integer data, since integer addition wraps exactly, so counting a few elements twice leaves the total unchanged
- When $n \ge W$ and the operation is idempotent, like `Max` or `Any`, so seeing an element twice cannot alter the result
<!-- YW5zOjM= -->
> The overlapping load revisits up to $W-1$ elements the main loop already saw. For `Max`, `Min` or `Any`, seeing an element twice changes nothing; for `Sum` or `Count` it counts them twice, whatever the element type, so those need a scalar tail (or a masked last step). $n \ge W$ is needed so the final full vector stays inside the span; alignment plays no role in validity.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Loop anatomy); Aula/class-10 deck, "Worked example 4: answer and interpretation", "Exercise 5: which is safe?"

Q: A dot product reads spans `a` and `b` with `Vector256.LoadUnsafe` in a loop `for (; i <= a.Length - 8; i += 8)`. Which precondition must the method enforce itself, and why does no runtime check catch it?
- That `a` is pinned with `fixed`, since `LoadUnsafe` takes a raw pointer and the GC may move the array during the loop
- That `a.Length` is a multiple of 8, since `LoadUnsafe` throws `IndexOutOfRangeException` on a partial final vector
- That `a.Length == b.Length`, since `LoadUnsafe` skips bounds checks, so a shorter `b` is read past its end silently
- That both spans are 32-byte aligned, since an unaligned `LoadUnsafe` on AVX2 hardware raises a fault at run time
<!-- YW5zOjI= -->
> The loop bound is derived from `a` alone, so every load from `b` is in range only if `b` is at least as long; `LoadUnsafe` gives up the bounds check that `b[i]` would have done, so a mismatch reads foreign memory with no exception (wrong answer or access violation). That is why the deck's `Dot` throws on a length mismatch first. `LoadUnsafe` takes a `ref`, which the GC tracks, so no pin is needed; partial vectors go to the scalar tail; unaligned loads are legal.
> Ref: rules/10_simd-intrinsics.md, Common pitfalls; Aula/class-10 deck, "Hardware intrinsics: guarded, with a fallback", "Pitfalls 1: guards, tails, bounds"

## assumptions

Q: The standard vector loop loads from wherever the span happens to start, treating unaligned vector loads as cheap. When does that assumption cost time on a modern core, and what do large kernels do?
- When one load straddles two cache lines it costs more, so large kernels may peel a few elements to reach an aligned start
- Every unaligned load faults and is replayed by the OS, so kernels must take their memory from `NativeMemory.AlignedAlloc`
- Unaligned loads cost the same as aligned ones in all cases, so peeling the start of a loop never changes its run time
- Unaligned loads switch off the JIT's vector path, so the loop silently runs scalar code until the address becomes aligned
<!-- YW5zOjA= -->
> On modern cores an unaligned vector load is legal and usually as fast as an aligned one; the exception is a load that splits two cache lines, which costs extra. For large streaming kernels that adds up, so they handle a few elements first to reach an aligned address. Alignment never decides whether the vector path runs, and no OS replay is involved.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Memory access); Aula/class-10 deck, "Memory access: loads, alignment, cache lines"; Kusswurm 2e ch 15

Q: `Unsafe.Add(ref r, i)` on a `ref` taken from `MemoryMarshal.GetReference`, and a pointer loop inside `fixed`, both remove bounds checks. What does each still assume, and what does the `ref` form keep?
- Both keep bounds checks in Debug builds; the `ref` form also needs `AllowUnsafeBlocks` and a pin while the loop runs
- Both assume your index stays in range; the `ref` form keeps GC tracking, so no pin is needed, while pointers need `fixed`
- Both turn an out-of-range index into a delayed exception; the `ref` form also pins the array implicitly while it lives
- Both assume the array lives on the LOH; the `ref` form keeps tracking only for arrays, while pointers work on any span
<!-- YW5zOjE= -->
> Removing the check means the code, not the runtime, guarantees the index is in range: an out-of-range `Unsafe.Add` or pointer access is memory corruption, not an exception, in every build. The difference is what the GC sees: a managed `ref` is tracked and updated if the object moves, so no pin is needed, while a raw pointer is valid only inside a `fixed` block (or on native memory). Only pointers need `unsafe` and `AllowUnsafeBlocks`.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Unsafe code); Aula/class-10 deck, "Unsafe code: what you give up", "Pointers vs managed refs: same loop (this machine)"; Hejlsberg 4e ch 18

## formal-results

Q: Inside a loop over $i$, one statement stores to `X[a*i + b]` and another loads from `X[c*i + d]`, with integer constants $a, b, c, d$. What does the GCD test state about a dependence between them, and what follows for vectorizing?
- A dependence exists whenever $a \ne c$, since the store and the load then move through `X` at different strides
- A dependence needs $\gcd(c, a)$ to divide $d - b$; if it does not, there is none, and the loop may vectorize
- A dependence needs $\gcd(a, b)$ to divide $\gcd(c, d)$; if it does, the loop can never be vectorized at all
- A dependence exists only if $a = c$ and $b < d$, since only then does a later iteration read an earlier store
<!-- YW5zOjE= -->
> Store and load touch the same element when $ai + b = cj + d$ for some iterations $i, j$; an integer solution needs $\gcd(c, a) \mid (d - b)$. The test is necessary, not sufficient (it ignores the loop bounds), so a failed divisibility proves independence. H&P's loop with store `B[4*i+5]` and load `B[2*i+4]` has $\gcd(2,4) = 2 \nmid -1$: no dependence. A loop writing `B[i+1]` and reading `B[i]` carries a true dependence at distance 1 and must be restructured first. RyuJIT does none of this analysis; you do it by hand.
> Ref: rules/10_simd-intrinsics.md, Key concepts (RyuJIT does not auto-vectorize loops); Aula/class-10 deck, "Vectorizability: loop-carried dependences (H&P 6e §4.5)"; H&P 6e §4.5

Q: A vector sum of $n$ elements uses $k \ge 1$ vector accumulators of $W$ lanes each and one horizontal sum at the end. Which statement of how it agrees with the plain scalar loop is correct?
- For `int` they agree only if no partial sum overflows; for `float` they agree whenever $k = 1$, as one register keeps the order
- For `int` and `float` alike they agree for every input, because the same multiset of numbers is added exactly once each
- For `int` they agree with a `checked` scalar loop for every input; for `float` they agree to the last bit when FMA is unused
- For `int` they agree with the unchecked scalar loop for every input and every $k$; for `float` they may differ in the last bits
<!-- YW5zOjM= -->
> Integer addition wraps modulo $2^{32}$ in every lane, and wrapping addition is associative and commutative, so any grouping gives the unchecked scalar result, overflow included. Floating-point addition is not associative: even with $k = 1$ the $W$ lanes hold $W$ separate partial sums, a different order from the scalar loop, so results differ in the last bits and tests must use a tolerance. A `checked` loop would throw where the vector code wraps.
> Ref: rules/10_simd-intrinsics.md, Key concepts (Loop anatomy); Aula/class-10 deck, "Proposition 3: when reassociation is exact", "Worked example 3: answer and interpretation"

## empirics

Q: You run `[DisassemblyDiagnoser]` (or `DOTNET_JitDisasm`) on a `Vector256<int>` sum on an x64 machine with AVX2. Which reading of the hot loop's listing is correct?
- `ymm` registers with packed ops such as `vpaddd` show the vector path ran; scalar `add`/`addss` there show it did not
- Any `xmm` register in the loop proves the JIT fell back to SSE, so the listing documents a failed AVX2 code generation step
- A bounds-check compare inside the hot loop is expected and harmless, since branch prediction hides its cost entirely
- `zmm` registers must appear for the loop to count as vectorized, because `ymm` registers hold scalar values on x64
<!-- YW5zOjA= -->
> The listing is the proof that the vector path is what ran: 256-bit work uses `ymm` registers and packed instructions (`vpaddd`, `vmovdqu`, `vpcmpeqb`), while scalar `add`/`addss` in the hot loop means the fallback ran. `xmm` alone is not proof of failure (scalar tails use them), `zmm` is the 512-bit form, and a bounds check left in the hot loop is exactly what `LoadUnsafe` was meant to remove, so its presence is a finding.
> Ref: rules/10_simd-intrinsics.md, Code patterns; Aula/class-10 deck, "Motivation 2: the same sum, eight lanes at a time", "Worked example 1: what the JIT made of it (this machine)"

Q: A kernel has `Vector512`, `Avx2`, `AdvSimd` and scalar paths, and your x64 machine supports AVX-512. How does the course say to show the slower x64 paths are correct, not just the fast one?
- Run the tests in Debug, where the JIT ignores `IsSupported` and so executes every branch of the dispatch in turn
- Trust the slower paths, because the JIT deletes the branches it cannot run, so they can never affect a result
- Re-run the tests with `DOTNET_EnableAVX512F=0`, then `DOTNET_EnableAVX2=0`, each time against the scalar reference
- Add `[DisassemblyDiagnoser]`, because the listing of the fast path also contains the code of every branch removed
<!-- YW5zOjI= -->
> The JIT folds `IsSupported`/`IsHardwareAccelerated` to constants for the machine, so on an AVX-512 box the other branches are never compiled and never tested. Turning the ISA off with the environment switches makes the JIT take the next path, which the tests then compare with the scalar reference for every length $0 \ldots 3W$ and unaligned starts. Removed branches do not appear in the listing; the `AdvSimd` path needs an Arm64 run.
> Ref: rules/10_simd-intrinsics.md, Common pitfalls; Aula/class-10 deck, "ISA dispatch: one path per capability, scalar always present", "Testing a vector kernel", "Pitfalls 3: correctness and maintenance"
