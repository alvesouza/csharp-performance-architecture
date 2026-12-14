---
quiz: "Class 02 — Data Representation and Bit-Level Tricks: foundations"
tags:
  foundations: "Foundations: bits, types and how a bit-level claim is built"
  formal-setup: "The encodings: two's complement and IEEE 754"
  conditions: "When a reordering or a bit hack is valid"
  assumptions: "Assumptions behind bit-level code and what each buys"
  formal-results: "Stating the overflow and bit-test results"
  empirics: "Measuring it: ratios, disassembly, input design"
---

## foundations

Q: A byte holds the bits `11111011`: read as `sbyte` it is $-5$, read as `byte` it is $251$. Which statement about where the meaning of an operation on those bits comes from is correct?
- The bits carry a type tag in hardware, so the CPU picks signed or unsigned arithmetic itself when it loads the value
- Meaning comes from the static type, but signed and unsigned addition need separate adders, so `sbyte` math costs more
- The instruction decides: C# picks it from the static type, e.g. `idiv` for `int` and `div` for `uint`; add is shared
- Meaning comes from the declared width only, so any two 8-bit types give the same result for every arithmetic operation
<!-- YW5zOjI= -->
> Bits plus context are information, and the context is the instruction: the CPU has no type tags, and C# chooses the instruction from the static type. Two's complement was designed so that addition and subtraction use the same adder for signed and unsigned values; only operations whose result depends on the interpretation (division, comparison, right shift, widening) get distinct instructions. Width alone does not fix the result, since `idiv` and `div` on the same bits differ.
> Ref: rules/02_data-representation.md, Key concepts (Two's complement); Aula/class-02 deck, "Motivation: bits + context = information"; CS:APP 3e §2.2

Q: The course replaces `lo <= x && x <= hi` with `(uint)(x - lo) <= (uint)(hi - lo)` in a hot loop over 32-bit `int` values. What does a complete case for that rewrite contain?
- The equivalence for $lo \le hi$ under arithmetic mod $2^{32}$, plus a same-run ratio showing the one-compare form wins
- Only the equivalence proof, since one compare is always faster than two, so a benchmark adds no information to the case
- Only a benchmark on one input, since a measured speed-up also shows that the two forms agree on every possible input
- The equivalence for every $lo$ and $hi$, since the cast to `uint` removes the sign and the order of the bounds is irrelevant
<!-- YW5zOjA= -->
> A rewrite needs two things: correctness (the two tests agree on every input satisfying the precondition $lo \le hi$, which follows from wrap-around arithmetic mod $2^{32}$) and a measured gain (a ratio against the original in the same run). A benchmark on one input says nothing about the other inputs, and a proof says nothing about speed, since the JIT may already compile the two-compare form well. Without $lo \le hi$ the difference $hi - lo$ wraps and the test accepts the wrong values.
> Ref: rules/02_data-representation.md, Key concepts (Unsigned range checks); Aula/class-02 deck, "Proposition 7: the one-compare range check"; CS:APP 3e §2.2.5

## formal-setup

Q: For a $w$-bit vector $\vec x = (x_{w-1},\dots,x_0)$ the course defines $B2U_w(\vec x)=\sum_{i=0}^{w-1}x_i2^i$. Which definition of the two's-complement value $B2T_w$, with its consequence, is correct?
- $B2T_w(\vec x) = (-1)^{x_{w-1}}\sum_{i=0}^{w-2}x_i2^i$, so zero has two encodings and the range is symmetric about zero
- $B2T_w(\vec x) = \sum_{i=0}^{w-1}x_i2^i - 2^{w-1}$, so every pattern is shifted by a bias and zero is encoded as $10\dots0$
- $B2T_w(\vec x) = -x_{w-1}2^{w-1} + \sum_{i=0}^{w-2}x_i2^i$, so negation is the bitwise NOT alone and zero has two distinct encodings
- $B2T_w(\vec x) = -x_{w-1}2^{w-1} + \sum_{i=0}^{w-2}x_i2^i$, so the range is $[-2^{w-1}, 2^{w-1}-1]$, one more negative value
<!-- YW5zOjM= -->
> The top bit carries weight $-2^{w-1}$ instead of $+2^{w-1}$. Hence the asymmetric range: there is one more negative value than positive, so $T\!Min_w$ is its own negation. Negation is $\lnot x + 1$, not $\lnot x$ (that is ones' complement, which has two zeros). The first option is sign-magnitude and the second a biased (excess) code, the scheme IEEE 754 uses for its exponent, not for integers.
> Ref: rules/02_data-representation.md, Key concepts (Two's complement); Aula/class-02 deck, "Definition: two's-complement encoding", "Negation and Math.Abs"; CS:APP 3e §2.2.3

Q: An IEEE 754 format has a sign bit $s$, a $k$-bit exponent field $e$ and a fraction field $f$. Which description of the value for each class of $e$ is correct?
- Normalized: $(-1)^s\,0.f\,2^{e-\text{bias}}$; $e=0$ is always an exact zero; $e$ all ones encodes the largest finite value
- Normalized: $(-1)^s\,1.f\,2^{e-\text{bias}}$, bias $2^{k-1}-1$; $e=0$: $0.f\,2^{1-\text{bias}}$; $e$ all ones: $\pm\infty$ or NaN
- Normalized: $(-1)^s\,1.f\,2^{e}$ with no bias at all; $e=0$ gives $1.f\,2^0$; $e$ all ones is $\pm\infty$ whatever $f$ holds
- Normalized: $(-1)^s\,1.f\,2^{e-\text{bias}}$, bias $2^{k}$; $e=0$ gives the subnormal $1.f\,2^{-\text{bias}}$; NaN has $f=0$
<!-- YW5zOjE= -->
> Normalized values have an implicit leading 1 and a biased exponent, bias $2^{k-1}-1$ (127 for `float`, 1023 for `double`). The field $e=0$ encodes zero and the subnormals $0.f \cdot 2^{1-\text{bias}}$, which give gradual underflow; the exponent $1-\text{bias}$ (not $-\text{bias}$) makes them continue the normalized range without a gap. All-ones $e$ is $\pm\infty$ when $f=0$ and NaN when $f\ne0$.
> Ref: rules/02_data-representation.md, Key concepts (IEEE 754); Aula/class-02 deck, "Definition: IEEE 754 fields", "Definition: the three classes of values"; CS:APP 3e §2.4.2

## conditions

Q: A compiler wants to split the loop `sum += a[i]` into four partial sums added together at the end. Under which condition is that reordering legal, i.e. guaranteed to give the same result bits?
- When `+` on the element type is associative, as for wrap-around `int` addition mod $2^{32}$; for `double` it changes rounding
- When the array length is a multiple of four ($n \bmod 4 = 0$), since each partial sum then sees its elements in the original order
- When the elements are all positive `double` values, since the rounding errors then share one sign and cancel across the sums
- When the loop runs in a `checked` context, since overflow checks then guarantee that each partial sum stays within range
<!-- YW5zOjA= -->
> Reordering a reduction is legal only if the operation is associative (and commutative). Unchecked integer addition is exactly addition mod $2^w$, which is. Floating-point addition rounds after every step, so $(a+b)+c$ and $a+(b+c)$ can differ, and same-sign errors accumulate rather than cancel; that is why the JIT never splits a `double` sum and you must do it yourself. In a `checked` context reordering can change whether an intermediate overflows, so it is not legal there either.
> Ref: rules/02_data-representation.md, Key concepts (Integer arithmetic; IEEE 754); Aula/class-02 deck, "Proposition 10: floating-point addition is not associative"; CS:APP 3e §2.4.5

Q: A branch-free `Min(x, y)` on 32-bit `int` computes `d = x - y` and returns `y + (d & (d >> 31))`. Under which condition does it return the true minimum?
- For every pair of `int` values, because `d >> 31` is an arithmetic shift and so the mask is always $0$ or $-1$
- Only when both inputs are non-negative, because the arithmetic shift of a negative `d` would bring in zeros from the left
- Whenever `x - y` does not overflow, since then the sign of `d` is the sign of $x-y$ and the mask picks the right input
- Only inside a `checked` context, because the wrapped difference is caught there and the mask is never computed from it
<!-- YW5zOjI= -->
> The hack reads the sign of $x - y$ from the top bit of `d`. That is valid only while the wrapped difference equals the true difference, i.e. while `x - y` does not overflow; with `x = int.MaxValue`, `y = -1` the difference wraps negative and the "minimum" is `x`. The mask is indeed $0$ or $-1$ for any `d`, which is why the first option sounds right, but a correct mask of a wrong sign is still wrong. Every bit hack has a domain.
> Ref: rules/02_data-representation.md, Key concepts (Bit hacks); Aula/class-02 deck, "The JIT already emits cmov", "Pitfalls: performance code"; MIT 6.172 L3

## assumptions

Q: A library calls `BitOperations.PopCount` in its hot loop, and its benchmark on a recent x64 desktop shows one `popcnt` per element. Which assumption does that result rest on, and what happens when it is dropped?
- That the code runs as a 64-bit process: in a 32-bit process the call throws `PlatformNotSupportedException` instead
- That the CPU supports the instruction: where it does not, the same C# runs a software fallback and the ratio changes
- That the data are random: on sparse words the JIT swaps `popcnt` for a Kernighan loop that runs fewer iterations
- That tiered compilation is on: with it off, intrinsics are never expanded and every call becomes a managed call
<!-- YW5zOjE= -->
> `BitOperations` methods are JIT intrinsics that compile to one instruction when the CPU has it (`Popcnt.X64.IsSupported`) and to a software fallback otherwise, so the result belongs to the hardware it was measured on: record the CPU model. The API does not throw on older hardware, the JIT does not inspect the data, and fully optimised code expands intrinsics whether or not tiering is enabled.
> Ref: rules/02_data-representation.md, Key concepts (BitOperations); Aula/class-02 deck, "System.Numerics.BitOperations: one instruction each", "Benchmarking bit-level code: what to control"; BitOperations API docs

Q: An FNV-style hash computes `h = h * 16777619u ^ c` and relies on arithmetic modulo $2^{32}$. The project later sets `<CheckForOverflowUnderflow>true</CheckForOverflowUnderflow>`. What breaks, and what is the fix?
- Nothing breaks, because the project switch applies only to signed types and the hash state `h` is declared as a `uint`
- The hash values change silently, since checked arithmetic saturates (clamps at `uint.MaxValue`) instead of wrapping
- The compiler rejects the code, since a multiplication that can overflow is a compile-time error once the switch is set
- The multiply throws `OverflowException` on its first wrap; mark the line `unchecked(...)` so wrap-around stays intended
<!-- YW5zOjM= -->
> The hash assumes the default unchecked semantics, where integer arithmetic wraps mod $2^w$. The project switch makes every non-annotated operation checked, signed or unsigned, so the first wrap throws. The fix is to state the assumption in code with `unchecked`, which keeps the algorithm correct under either project setting. Checked arithmetic never saturates, and only constant expressions are checked at compile time.
> Ref: rules/02_data-representation.md, Key concepts (Integer arithmetic), Code patterns; Aula/class-02 deck, "C#: unchecked by default; checked costs a branch", "Proposition 4: unsigned addition"; Richter 4e ch 5

## formal-results

Q: Let $x, y$ be $w$-bit two's-complement values and $s = x + y$ computed mod $2^w$. Which statement of the signed-overflow condition is correct and complete?
- $s$ overflowed if and only if $s < x$ as unsigned values, the same test as unsigned carry, since the adder is shared
- $s$ overflowed if and only if $x$ and $y$ have different signs, since only then can the sum leave $[T\!Min_w, T\!Max_w]$
- $s$ overflowed if $s$ is negative while $x$ is positive; no other sign pattern can produce a signed overflow in addition
- $s$ overflowed if and only if $x$ and $y$ have the same sign and $s$ has the other sign; mixed signs never overflow
<!-- YW5zOjM= -->
> With mixed signs the true sum lies between $x$ and $y$, so it is always representable. With equal signs it can leave the range, and then wrapping by $2^w$ flips its sign: positive overflow gives a negative $s$, negative overflow a non-negative one. The "if and only if" matters: the third option names only the positive case and misses negative overflow. The unsigned test $s < x$ detects carry, a different event.
> Ref: Aula/class-02 deck, "Proposition 5: proof and the overflow rule"; rules/02_data-representation.md, Key concepts (Integer arithmetic); CS:APP 3e §2.3.2

Q: For an unsigned $w$-bit value $x$, which statement about the test $x \mathbin{\&} (x-1) = 0$ is correct and complete?
- For $x > 0$ it holds if and only if $x$ is a power of two; it also holds at $x = 0$, hence the extra $x \ne 0$ guard
- It holds if and only if $x$ is a power of two for every $x$, since $x-1$ wraps to all ones at $x=0$ and the AND is non-zero
- For $x > 0$ it holds if and only if $x$ is odd, since subtracting one clears only the lowest bit of the value being tested
- For $x > 0$ it holds if and only if $x$ is a power of two minus one, since then $x-1$ has every lower bit set to one
<!-- YW5zOjA= -->
> $x \mathbin{\&} (x-1)$ clears the lowest set bit, so it is zero exactly when $x$ had at most one set bit. For $x>0$ that means a power of two; at $x = 0$ the AND is $0 \mathbin{\&} \text{anything} = 0$, which is why the pattern is written `x != 0 && (x & (x - 1)) == 0` and why `BitOperations.IsPow2` handles the edge case for you. Dropping the hypothesis $x > 0$ makes zero a "power of two".
> Ref: rules/02_data-representation.md, Key concepts (Bit hacks); Aula/class-02 deck, "Proposition 11: three identities on the lowest set bit"; MIT 6.172 L3

## empirics

Q: You claim that `BitOperations.PopCount` beats a SWAR popcount on your machine because it compiles to one `popcnt`. Which evidence does the course require for that claim?
- The Mean of each method from separate runs plus the CPU model, since the instruction count follows from the C# alone
- A ratio from one run plus a note that `popcnt` exists on x64, since every x64 core executes it in a single cycle
- A same-run ratio, the `popcnt` seen in the `[DisassemblyDiagnoser]` output, and the CPU model the code depends on
- The `[MemoryDiagnoser]` column showing zero allocations for both, since allocation separates intrinsics from loops
<!-- YW5zOjI= -->
> The claim has a speed part and a mechanism part. The speed part is a ratio against the baseline in one run; the mechanism part is the instruction itself, read from the disassembly the diagnoser writes, because the same C# compiles to a call on hardware without the instruction. That dependence is also why the CPU model is named. Separate runs mix in drift, and neither method allocates, so the memory column cannot tell them apart.
> Ref: rules/02_data-representation.md, Learning goals; Aula/class-02 deck, "Real code: SWAR vs. the naive loop", "Benchmarking bit-level code: what to control", "Lab brief"

Q: The lab extension compares Kernighan's popcount loop on sparse and on dense bit patterns. Which benchmark design measures the data dependence rather than an artefact?
- Generate a new random array inside each `[Benchmark]` call, so that the branch predictor never sees the same input twice
- Fill two fixed-seed arrays in `[GlobalSetup]`, one sparse and one dense, assert the counts agree, and compare in one run
- Use an array of all-zero words for the sparse case and report ns per call, since zero set bits isolates the loop overhead
- Run sparse and dense on different days with the same code, so each run has the whole machine and cold caches for both
<!-- YW5zOjE= -->
> Inputs built once in `[GlobalSetup]` with a fixed seed keep generation cost out of the timing and make the run reproducible; asserting that every variant returns the same count guards correctness; both patterns in one run share machine state, so their ratio is meaningful. Generating inside the benchmark times the generator, an all-zero array is a degenerate case that never enters the loop, and runs on different days mix in drift.
> Ref: rules/02_data-representation.md, Code patterns; Aula/class-02 deck, "Benchmarking bit-level code: what to control", "Lab brief"
