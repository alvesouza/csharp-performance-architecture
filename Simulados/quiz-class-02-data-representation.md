---
quiz: "Class 02 — Data Representation and Bit-Level Tricks: concepts"
tags:
  ints: "Two's complement, overflow, shifts and division"
  bits: "Unsigned tricks, bit hacks and BitOperations"
  floats: "IEEE 754, Half and decimal"
---

## ints

Q: With `int big = int.MaxValue;` in a project that does not set `<CheckForOverflowUnderflow>`, what happens when `big + 1` is evaluated at run time outside any `checked` block?
- It throws an OverflowException, because C# integer arithmetic is checked unless told otherwise
- It saturates at int.MaxValue, because the hardware clamps signed results to the largest value
- It wraps silently to int.MinValue, because integer arithmetic is modulo 2^32 unless checked
- It is promoted to a long automatically, so the result is the exact mathematical sum 2^31
<!-- YW5zOjI= -->
> C# integer arithmetic is unchecked by default: it is arithmetic modulo $2^{32}$, so `int.MaxValue + 1` wraps to `int.MinValue`. Only a `checked` context or the project switch makes it throw — assuming it throws by default is the classic pitfall. (Constant expressions are the exception: they are checked at compile time, which is why the stem uses a variable.)
> Ref: rules/02_data-representation.md, Key concepts (Integer arithmetic) and Common pitfalls; CS:APP 3e §2.3

Q: Why does `int.MinValue` have no positive counterpart, so that `Math.Abs(int.MinValue)` throws?
- The two's-complement range is asymmetric: there is one more negative value than positive ones
- The sign bit is stored separately, so negating int.MinValue would need a ninth byte of storage
- Two's complement has two encodings of zero, which uses up the slot of the positive counterpart
- Math.Abs converts its input to double first, and the conversion loses the lowest bit of it
<!-- YW5zOjA= -->
> The range is $[-2^{w-1},\,2^{w-1}-1]$: $T\!Min$ has no positive partner, and $-T\!Min = T\!Min$. Two's complement has exactly one zero — two zeros belong to sign-magnitude encodings, not to this one.
> Ref: rules/02_data-representation.md, Key concepts (Two's complement); CS:APP 3e §2.2

Q: The JIT compiles signed `int` division `x / 2` into more instructions than unsigned `uint` division `x / 2`. Why?
- Signed division always uses the slow idiv instruction, while unsigned division is one shift
- The signed version must check for overflow first, since int.MinValue / 2 throws at run time
- Unsigned values sit in wider registers, so their shift needs no extra masking afterwards
- Signed division rounds toward zero, so negative values need a bias before the arithmetic shift
<!-- YW5zOjM= -->
> An arithmetic right shift rounds toward minus infinity, but C# division rounds toward zero. For negative values the JIT adds a bias ($2^k-1$) before the shift; unsigned values are never negative, so a plain logical shift suffices. Neither version uses `idiv` for a power-of-two constant.
> Ref: rules/02_data-representation.md, Key concepts (Integer arithmetic); CS:APP 3e §2.3

Q: In C#, what is the value of `1 << 32` when the left operand is an `int`?
- Zero, because every bit is shifted out of the 32-bit value and zeros fill in from the right
- One, because the shift count is masked to its low five bits, so the count becomes zero
- An OverflowException is thrown, because the count is out of range for a 32-bit operand
- int.MinValue, because the single set bit wraps around into the sign position of the result
<!-- YW5zOjE= -->
> C# masks the shift count: for a 32-bit operand it uses `n & 31`, and `32 & 31 == 0`, so the expression is `1 << 0 == 1`. Expecting zero is the natural guess, and it is wrong; for a `long` the mask is `n & 63`.
> Ref: rules/02_data-representation.md, Key concepts (Shifts in C#); CS:APP 3e §2.1

## bits

Q: Why does the single test `(uint)i < (uint)length` also reject a negative index `i`?
- A negative i reinterpreted as uint becomes a huge value, so it fails the less-than test too
- The cast to uint throws an OverflowException for negative i, which the caller then catches
- The cast clears the sign bit of i, turning it into a small positive index inside the range
- Unsigned comparison checks the sign bit first and branches out when it finds it set to one
<!-- YW5zOjA= -->
> A cast between `int` and `uint` keeps the bits and reinterprets them: a negative `int` becomes a value of at least $2^{31}$, larger than any array length. One unsigned compare thus replaces two signed ones — exactly how the JIT writes its own bounds checks. An unchecked cast never throws.
> Ref: rules/02_data-representation.md, Key concepts (Unsigned range checks); CS:APP 3e §2.2

Q: What does `BitOperations.PopCount` compile to on an x64 CPU that supports the instruction?
- A loop of 64 shifts and masks that the JIT unrolls fully, with no branches left inside it
- The SWAR sequence of masks and a final multiply, inlined directly into the calling method
- A call into a native runtime helper, since the JIT never emits population-count instructions
- A single popcnt instruction, because the JIT treats the method as a hardware intrinsic
<!-- YW5zOjM= -->
> `BitOperations` methods are JIT intrinsics: when the CPU supports the instruction they become one instruction (`popcnt`), and a software fallback runs only otherwise. That is why the BCL call beats a hand-written SWAR sequence, which is several instructions. Confirm it with `[DisassemblyDiagnoser]`.
> Ref: rules/02_data-representation.md, Key concepts (BitOperations); CS:APP 3e §2.1

Q: Kernighan's popcount runs `while (x != 0) { x &= x - 1; c++; }`. Compared with the branch-free SWAR version, for which inputs is it faster?
- Dense words with most bits set, since each pass of the loop clears several set bits at once
- Any input at all, since a loop with fewer instructions per pass always beats straight-line code
- Sparse words with few bits set, since the loop runs once per set bit and then exits early
- Words whose set bits are adjacent, since the expression clears a whole run of ones per step
<!-- YW5zOjI= -->
> `x & (x - 1)` clears only the lowest set bit, so the loop runs once per set bit: few iterations for sparse words, many for dense ones, where SWAR's fixed short sequence wins. Its loop branch also depends on the data, which matters for prediction in class 05.
> Ref: rules/02_data-representation.md, Key concepts (Bit hacks); CS:APP 3e §2.1

Q: A branch-free absolute value is written `int m = x >> 31; return (x ^ m) - m;`. Why does `x >> 31` work as a mask here?
- It is a logical shift, so it yields 1 for negative x and 0 otherwise, a flag the XOR consumes
- On an int it is an arithmetic shift, so it yields all ones for negative x and zero otherwise
- Its count is masked to zero, so it returns x itself, and the XOR then cancels the sign bit
- It rotates the sign bit into bit zero, so the subtraction adds one only for negative inputs
<!-- YW5zOjE= -->
> `>>` on a signed type is arithmetic: it copies the sign bit, giving $m = -1$ (all ones) for negative $x$ and $0$ otherwise. Then $(x \oplus m) - m$ is $\lnot x + 1 = -x$ when negative and $x$ when not. A logical shift (`>>>`) would give 1, not a usable mask; the count 31 is not masked away.
> Ref: rules/02_data-representation.md, Key concepts (Bit hacks and Shifts in C#); CS:APP 3e §2.2

## floats

Q: Why will the JIT not split a loop `sum += a[i]` over a `double[]` into several independent accumulators on its own?
- Doubles live in vector registers, which the JIT cannot assign to more than one accumulator
- The loop's bounds checks stop the JIT from proving that the iterations are fully independent
- Double addition is too slow to pipeline, so extra accumulators would never overlap any work
- Floating-point addition is not associative, so reordering the sum would change its result
<!-- YW5zOjM= -->
> $(a+b)+c \neq a+(b+c)$ in floating point, so splitting one sum into several changes the last bits of the result. The JIT must preserve your order; multiple accumulators and SIMD are your decision (classes 04 and 10). Double addition pipelines well — that is precisely what extra accumulators would exploit.
> Ref: rules/02_data-representation.md, Key concepts (IEEE 754); CS:APP 3e §2.4

Q: A team stores a large array of model weights as `Half` and expects the arithmetic on each weight to run faster than with `float`. What is wrong with that expectation?
- In .NET Half is a storage format: arithmetic converts to float, so it saves bytes, not maths time
- Half has no exponent field, so it cannot represent the fractional weights a model usually holds
- Half arithmetic is done in software like decimal, so it is slower than float and saves no memory
- Half uses a 16-bit decimal coefficient, so every operation needs a base-10 scaling step first
<!-- YW5zOjA= -->
> `Half` (1+5+10 bits) is worth it for large arrays read in bulk because it halves the bytes moved, but each operation converts to `float` and back, so the maths is not faster. It is a binary IEEE format with an exponent; the software base-10 type is `decimal`, which is 16 bytes, not 2.
> Ref: rules/02_data-representation.md, Key concepts (IEEE 754 and decimal); CS:APP 3e §2.4
