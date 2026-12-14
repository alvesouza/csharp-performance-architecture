---
quiz: "Class 02 — Data Representation and Bit-Level Tricks: concepts"
tags:
  foundations: "Foundations: the encodings and what they can represent"
  ints: "Two's complement, overflow and division"
  bits: "Unsigned tricks, bit hacks and their domains"
  floats: "IEEE 754 order of operations and Half"
---

## foundations

Q: A $w$-bit pattern read as two's complement has value $x$; read as unsigned it has value $B2U_w$, and $B2U_w - B2T_w = x_{w-1}2^w$. For a negative `int` $x$ ($w = 32$), what is `(uint)x`, and what does the cast cost?
- $-x$, the magnitude of $x$, obtained by a negation that the JIT inserts before the bits are reinterpreted
- $x + 2^{w}$: the same bits reread with top weight $+2^{w-1}$ instead of $-2^{w-1}$; no instruction runs
- $2^{w} - 1 - x$, the bitwise complement of the pattern, because the cast flips every bit of a negative value
- $x + 2^{w-1}$: the bits with the sign bit cleared, because the cast drops the top bit and keeps the rest
<!-- YW5zOjE= -->
> Only the top term of the two definitions differs: $x_{w-1}2^{w-1} - (-x_{w-1}2^{w-1}) = x_{w-1}2^w$, and $x_{w-1}=1$ exactly when $x<0$. So $T2U_w(x) = x + 2^w$ for negative $x$: `(uint)-1` is $2^{32}-1$. An unchecked cast keeps the bits, so it costs nothing; this is what makes the one-compare range check `(uint)i < (uint)a.Length` free.
> Ref: Aula/class-02 deck, "Proposition 2: casting between signed and unsigned", "Definition: two's-complement encoding"; rules/02_data-representation.md, Key concepts (Two's complement); CS:APP 3e §2.2.4

Q: An IEEE 754 format stores $n$ fraction bits, so it has $n+1$ significant bits counting the implied leading 1. Which integers does it represent exactly?
- Every integer with $|x| \le 2^{n}$; above it the spacing doubles, so $2^{n}+1$ is the first integer to be rounded
- Every integer up to the largest finite value, since the exponent only scales the significand and loses no digits
- Every integer with $|x| < 2^{\text{Bias}}$, since the bias sets where the gap between neighbours first exceeds one
- Every integer with $|x| \le 2^{n+1}$; above it the spacing is 2, so $2^{n+1}+1$ is the first integer to be rounded
<!-- YW5zOjM= -->
> In the binade $[2^E, 2^{E+1})$ neighbours are $2^{E-n}$ apart. For $E \le n$ the step is at most 1, so every integer up to $2^{n+1}$ is hit; at $E = n+1$ the step becomes 2. For `float` ($n = 23$): $2^{24} = 16{,}777{,}216$ is exact and `(float)16777217` is $16{,}777{,}216$ (observed on .NET 10). Precision is relative: about $2^{-n}$ of the value everywhere.
> Ref: Aula/class-02 deck, "Proposition 9: spacing (ulp) and exact integers", "Proposition 8: range and precision of a format"; rules/02_data-representation.md, Key concepts (IEEE 754); CS:APP 3e §2.4

## ints

Q: With `int big = int.MaxValue;` in a project that does not set `<CheckForOverflowUnderflow>`, what happens when `big + 1` is evaluated at run time outside any `checked` block?
- It throws an OverflowException, because C# integer arithmetic is checked unless told otherwise
- It saturates at int.MaxValue, because the hardware clamps signed results to the largest value
- It wraps silently to int.MinValue, because integer arithmetic is modulo 2^32 unless checked
- It is promoted to a long automatically, so the result is the exact mathematical sum 2^31
<!-- YW5zOjI= -->
> C# integer arithmetic is unchecked by default: arithmetic modulo $2^{32}$, so `int.MaxValue + 1` wraps to `int.MinValue`. Only a `checked` context or the project switch makes it throw; `checked` turns the `lea` into `add` + `jo` and needs a frame for the throw call. Constant expressions are checked at compile time, which is why the stem uses a variable.
> Ref: Aula/class-02 deck, "C#: unchecked by default; checked costs a branch", "Pitfalls: integers"; rules/02_data-representation.md, Key concepts (Integer arithmetic); CS:APP 3e §2.3

Q: The JIT compiles signed `int` division `x / 16` into five instructions but unsigned `uint` division `x / 16` into one shift. Why?
- Signed division always uses the slow idiv instruction, while unsigned division is one shift
- The signed version must check for overflow first, since int.MinValue / 16 throws at run time
- Unsigned values sit in wider registers, so their shift needs no extra masking afterwards
- Signed division rounds toward zero, so negative values need a bias before the arithmetic shift
<!-- YW5zOjM= -->
> An arithmetic right shift gives $\lfloor x/2^k\rfloor$, which rounds toward $-\infty$; C# division rounds toward zero. For negative $x$ the JIT adds the bias $2^k-1$ first: `sar eax,31` makes a sign mask, `and 15` turns it into the bias only when negative, then `add` and `sar`. Unsigned values are never negative, so one logical shift is exact. No `idiv` either way. Example: `-7 >> 3` is $-1$ but `-7 / 8` is 0.
> Ref: Aula/class-02 deck, "Proposition 6: dividing by $2^k$ with shifts", "Proposition 6 in real JIT output"; rules/02_data-representation.md, Key concepts (Integer arithmetic); CS:APP 3e §2.3.7

Q: On .NET 10 x64, what does the JIT emit for `uint` division `x / 7` by the constant 7?
- A multiply by the precomputed constant $\lceil 2^{64}/7\rceil$ that keeps the high half of the product, with no divide
- A `div` instruction, because only divisors of the form $2^k$ become shifts and all other divisors need the divider
- A short loop of shifts and subtractions, since long division by $7 = 2^3-1$ needs only three bits per step
- A conversion to `double`, one `vdivsd` and a truncation back, because the FP divider is faster than the integer one
<!-- YW5zOjA= -->
> With $m = \lceil 2^{64}/7\rceil$ = `0x2492492492492493`, `mulx` keeps the high 64 bits of $x\cdot m$, which is $\lfloor x/7\rfloor$ for every 32-bit $x$; the signed version adds a correction and the sign bit to round toward zero. Only a divisor unknown at JIT time runs the hardware divider (`cdq; idiv`), one of the slowest integer instructions. Hence: hoist a loop-invariant divisor and multiply by a precomputed reciprocal.
> Ref: Aula/class-02 deck, "Dividing by other constants: multiply by a reciprocal", "Dividing by a variable", "Misconceptions"; rules/02_data-representation.md, Key concepts (Integer arithmetic); Fog, instruction_tables (DIV/IDIV latencies)

## bits

Q: Why does the single test `(uint)i < (uint)length` also reject a negative index `i`?
- A negative i reinterpreted as uint becomes a huge value, so it fails the less-than test too
- The cast to uint throws an OverflowException for negative i, which the caller then catches
- The cast clears the sign bit of i, turning it into a small positive index inside the range
- Unsigned comparison checks the sign bit first and branches out when it finds it set to one
<!-- YW5zOjA= -->
> A cast between `int` and `uint` keeps the bits: a negative `int` becomes a value of at least $2^{31}$, larger than any array length. One unsigned compare (`jae`/`setbe` are unsigned condition codes) replaces two signed ones — exactly the JIT's own array bounds check, which reads `Length` at offset 8. An unchecked cast never throws.
> Ref: Aula/class-02 deck, "Proposition 7: the one-compare range check", "Proposition 7 in real JIT output"; rules/02_data-representation.md, Key concepts (Unsigned range checks); CS:APP 3e §2.2

Q: `static int AbsNoBranch(int x) { int m = x >> 31; return (x ^ m) - m; }` is called with `int.MinValue`. What happens, and how does that compare with `Math.Abs`?
- It throws OverflowException like `Math.Abs`, because subtracting the all-ones mask overflows in a checked way
- It returns `int.MinValue` silently while `Math.Abs` throws, because $-T\!Min$ is not representable and it wraps
- It returns `int.MaxValue`, the nearest representable magnitude, while `Math.Abs` throws for the same input
- It returns 0, because XOR with the all-ones mask of $T\!Min$ cancels every bit before the mask is subtracted
<!-- YW5zOjE= -->
> `x >> 31` on an `int` is arithmetic, so $m=-1$ for negative $x$ and $(x\oplus m)-m = \sim x + 1 = -x$. For $T\!Min$: $\sim T\!Min = T\!Max$, and $T\!Max + 1$ wraps to $T\!Min$, observed on .NET 10. `Math.Abs` checks after `neg` and throws, because the range $[-2^{31}, 2^{31}-1]$ has no positive partner for $T\!Min$. Branch-free is not the same as correct: every bit hack has a domain.
> Ref: Aula/class-02 deck, "Branch-free absolute value", "Negation and Math.Abs"; rules/02_data-representation.md, Key concepts (Bit hacks); CS:APP 3e §2.3.3

Q: Kernighan's popcount runs `while (x != 0) { x &= x - 1; c++; }`. Compared with the branch-free SWAR version, for which inputs is it faster?
- Dense words with most bits set, since each pass of the loop clears several set bits at once
- Any input at all, since a loop with fewer instructions per pass always beats straight-line code
- Sparse words with few bits set, since the loop runs once per set bit and then exits early
- Words whose set bits are adjacent, since the expression clears a whole run of ones per step
<!-- YW5zOjI= -->
> $x \mathbin{\&} (x-1)$ clears only the lowest set bit (the JIT emits one BMI1 `blsr` for it), so the loop runs once per set bit: few iterations for sparse words, many for dense ones, where SWAR's fixed 19 branch-free instructions win. The exit branch depends on the data, so on random words the predictor must guess the count — the reason the lab sweeps a `Density` parameter.
> Ref: Aula/class-02 deck, "Proposition 11: three identities on the lowest set bit", "Proposition 11 in hardware: blsr", "Real code: SWAR vs. the naive loop"; rules/02_data-representation.md, Key concepts (Bit hacks)

## floats

Q: Why will the JIT not split a loop `sum += a[i]` over a `double[]` into several independent accumulators on its own?
- Doubles live in vector registers, which the JIT cannot assign to more than one accumulator
- The loop's bounds checks stop the JIT from proving that the iterations are fully independent
- Double addition is too slow to pipeline, so extra accumulators would never overlap any work
- Floating-point addition is not associative, so reordering the sum would change its result
<!-- YW5zOjM= -->
> With $p = 10^{20}$, $r = -10^{20}$, $c = 3.14$: $(p+r)+c = 3.14$ but $p+(r+c) = 0$ (observed on .NET 10). A compiler that must preserve results cannot reorder, so the listing is one serial chain of scalar adds into the same register, bounded by FP-add latency. Splitting into partial sums is your decision, and it changes the last bits (classes 04 and 10).
> Ref: Aula/class-02 deck, "Proposition 10: floating-point addition is not associative", "Proposition 10 in real JIT output: one serial chain"; rules/02_data-representation.md, Key concepts (IEEE 754); CS:APP 3e §2.4.5

Q: A team stores a large array of model weights as `Half` and expects the arithmetic on each weight to run faster than with `float`. What is wrong with that expectation?
- In .NET Half is a storage format: arithmetic converts to float, so it saves bytes, not maths time
- Half has no exponent field, so it cannot represent the fractional weights a model usually holds
- Half arithmetic is done in software like decimal, so it is slower than float and saves no memory
- Half uses a 16-bit decimal coefficient, so every operation needs a base-10 scaling step first
<!-- YW5zOjA= -->
> One `Half` add on this JIT is 80 instructions (344 bytes): both operands converted to `float` by integer bit manipulation, one `vaddss`, and a rounding conversion back; the core's F16C conversion instructions were not used. `Half` (1+5+10 bits, largest finite 65504) pays off for large arrays read in bulk because it halves the bytes moved; compute in `float`. The software base-10 type is `decimal`, 16 bytes.
> Ref: Aula/class-02 deck, "Half: a storage format", "Pitfalls: performance code"; rules/02_data-representation.md, Key concepts (IEEE 754 and decimal); CS:APP 3e §2.4
