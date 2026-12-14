# Unit 02 - Data representation and bit-level tricks

> **Class** - 02 (deck: Aula/class-02/class-02-data-representation.pdf; lab: Labs/lab-02-data-representation/)
> **Main book** - CS:APP 3e §2.1-2.4 (Information Storage; Integer Representations; Integer Arithmetic; Floating Point)
> **Other refs** - Stallings 8e ch 9 (Computer Arithmetic); Richter 4e ch 5 (Primitive, Reference, and Value Types), ch 15 (Enumerated Types and Bit Flags); Hejlsberg 4e ch 4 (Types); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 7 (CPU-Bound Benchmarks, section Arithmetic: denormalized numbers, integer division); `System.Numerics.BitOperations` docs <https://learn.microsoft.com/en-us/dotnet/api/system.numerics.bitoperations>
> **Model course** - CMU 15-213 L2 (Bits, Bytes, & Integers); Cornell CS 3410 wk 1-2 (Numbers, Float; Minifloat assignment); MIT 6.172 L3 (Bit Hacks); Harvard CS 61 data representation

---
## Learning goals

- Convert between unsigned, two's-complement and IEEE 754 encodings by hand, and predict overflow and rounding.
- Use C#'s `checked`/`unchecked` semantics, shift rules and unsigned types deliberately.
- Replace branches and loops with mask arithmetic and `BitOperations` intrinsics where it pays.
- Explain the relative cost of `int`, `long`, `float`, `double`, `decimal` and `Half`, and when each is right.
- Read the JIT's output to confirm that a bit operation became a single instruction (`popcnt`, `lzcnt`, `tzcnt`, `rol`).

## Key concepts

**Two's complement** (CS:APP §2.2.3). For a $w$-bit vector $x$:
$$B2T_w(x) = -x_{w-1}2^{w-1} + \sum_{i=0}^{w-2} x_i 2^i, \qquad T\!Min_w = -2^{w-1},\; T\!Max_w = 2^{w-1}-1.$$
Negation is $-x = \lnot x + 1$; $T\!Min$ is its own negation. Casting between `int` and `uint` keeps the bits and reinterprets them.

**Integer arithmetic** (CS:APP §2.3) is arithmetic modulo $2^w$. C# integer arithmetic is **unchecked by default** (wraps), unless the project sets `<CheckForOverflowUnderflow>true</CheckForOverflowUnderflow>` or the code is in a `checked` context, where overflow throws `OverflowException` (an extra compare-and-branch per operation; constant expressions are always checked at compile time).
- Signed overflow detection: $s = x + y$ overflowed iff $x$ and $y$ have the same sign and $s$ has a different one.
- Multiplication by a constant becomes shifts and adds/`lea`; division by a power of two is a shift, but for signed values the JIT adds a bias so that it rounds toward zero (CS:APP §2.3.7). Division by a non-power-of-two constant becomes a multiply by a "magic" reciprocal. Division by a variable is one of the slowest integer instructions: hoist it or replace it.

**Shifts in C#.** The shift count is masked: `x << n` uses `n & 31` for 32-bit and `n & 63` for 64-bit operands. `>>` is arithmetic on signed types and logical on unsigned; C# 11 added `>>>` (logical shift on signed types).

**Unsigned range checks.** `(uint)(x - lo) <= (uint)(hi - lo)` tests $lo \le x \le hi$ with one compare; `(uint)i < (uint)a.Length` is exactly how the JIT writes bounds checks, and writing it yourself lets the JIT drop its own.

**IEEE 754** (CS:APP §2.4). Value $V = (-1)^s \cdot M \cdot 2^E$ with a $k$-bit exponent field biased by $2^{k-1}-1$: normalized ($M = 1.f$), denormalized (exponent field 0, gradual underflow), infinities and NaN (exponent all ones). `float`: 1+8+23 bits; `double`: 1+11+52; `Half`: 1+5+10 (a storage format; arithmetic converts to `float`). Floating-point addition is **not associative**, so neither the compiler nor the JIT will reorder a float sum for you (this blocks automatic unrolling with multiple accumulators and auto-vectorization; units 04 and 10 do it by hand). NaN compares false with everything, including itself.

**`decimal`** is a 128-bit decimal floating type implemented in software: exact for base-10 money, many times slower than `double` (measure it in the lab). `BigInteger` is arbitrary precision and allocates.

**Bit hacks** (MIT L3, CS:APP §2.1 problems):
- $x \mathbin{\&} (x-1)$ clears the lowest set bit; $x \mathbin{\&} (-x)$ isolates it; $x \mathbin{\&} (x-1) = 0$ tests a power of two (for $x > 0$).
- Branch-free sign mask: `x >> 31` is $0$ or $-1$; $|x| = (x \oplus m) - m$ with $m = x \gg 31$.
- SWAR popcount: add bit counts in 2-, 4-, 8-bit fields in parallel with masks `0x5555…`, `0x3333…`, `0x0F0F…`, then multiply by `0x0101…` and take the top byte.
- Kernighan's popcount loop runs once per set bit: fast for sparse words, data-dependent for dense ones.

**`BitOperations`** (`System.Numerics`): `PopCount`, `LeadingZeroCount`, `TrailingZeroCount`, `Log2`, `RotateLeft/Right`, `IsPow2`, `RoundUpToPowerOf2`. The JIT treats them as intrinsics: one instruction when the CPU supports it (`Popcnt.X64.IsSupported`, `Lzcnt`, `Bmi1`), a software fallback otherwise. Generic math exposes the same through `IBinaryInteger<T>` (`int.PopCount`, `ulong.LeadingZeroCount`).

**Endianness.** x86-64 and Arm64 (as .NET runs it) are little-endian. Use `BinaryPrimitives.ReadInt32BigEndian` etc. for wire formats; the JIT turns the byte swap into `bswap`/`movbe`/`rev`.

**`[Flags]` enums** (Richter ch 15) are integers: `(flags & F.X) != 0` is one `test`. `Enum.HasFlag` is a JIT intrinsic in .NET Core and no longer boxes.

## Common pitfalls

- Assuming `int` overflow throws: by default it wraps silently.
- `Math.Abs(int.MinValue)` throws `OverflowException`; the branch-free mask version returns `int.MinValue`.
- Mixing `int` and `uint` in comparisons: C# promotes both to `long`, which is correct but may defeat the single-compare trick you meant.
- `x << 32` on an `int` is `x`, not 0 (count masked to 0).
- Comparing floats with `==` after arithmetic; using `float` to accumulate long sums (rounding error grows with $n$).
- Using `decimal` in a numeric kernel "for precision" when the data are physical measurements.
- Writing a bit hack the BCL already exposes: `BitOperations` becomes one instruction; hand-written SWAR is several.
- `BitConverter.GetBytes` in a loop (allocates); use `BinaryPrimitives` on a `Span<byte>`.

## Code patterns

Popcount family for the lab (all must return the same value; assert it in `[GlobalSetup]`):

```csharp
static int PopNaive(ulong x)
{
    int c = 0;
    for (int i = 0; i < 64; i++) c += (int)((x >> i) & 1);
    return c;
}

static int PopKernighan(ulong x)
{
    int c = 0;
    while (x != 0) { x &= x - 1; c++; }   // one iteration per set bit
    return c;
}

static int PopSwar(ulong x)
{
    x -= (x >> 1) & 0x5555_5555_5555_5555UL;
    x = (x & 0x3333_3333_3333_3333UL) + ((x >> 2) & 0x3333_3333_3333_3333UL);
    x = (x + (x >> 4)) & 0x0F0F_0F0F_0F0F_0F0FUL;
    return (int)((x * 0x0101_0101_0101_0101UL) >> 56);
}

static int PopIntrinsic(ulong x) => BitOperations.PopCount(x);  // popcnt when supported
```

Branch-free helpers and range checks:

```csharp
static int AbsNoBranch(int x) { int m = x >> 31; return (x ^ m) - m; }
static bool InRange(int x, int lo, int hi) => (uint)(x - lo) <= (uint)(hi - lo);
static int NextPow2(uint x) => (int)BitOperations.RoundUpToPowerOf2(x);
```

Checked arithmetic where overflow is a bug, unchecked where it is the algorithm:

```csharp
long total = checked(a * b);              // throws on overflow
uint h = unchecked(h * 16777619u ^ c);    // FNV-style hash: wrap-around intended
```

Reinterpreting float bits without unsafe code:

```csharp
int bits = BitConverter.SingleToInt32Bits(f);
int exponent = ((bits >> 23) & 0xFF) - 127;  // unbiased, normalized values only
```

## Self-check questions

1. What are $T\!Min_8$ and $T\!Max_8$, and what is `(sbyte)(-128 * -1)` in an unchecked context?
2. Why does the JIT add a bias when compiling `x / 8` for a signed `int`, and not for a `uint`?
3. Show that `(uint)(x - lo) <= (uint)(hi - lo)` is equivalent to `lo <= x && x <= hi` for `lo <= hi`.
4. Why can't the JIT turn `for (...) sum += a[i];` over `double[]` into four independent accumulators?
5. Which inputs make Kernighan's popcount faster than SWAR, and which make it slower?
6. How would you confirm, from the disassembly, that `BitOperations.PopCount` compiled to `popcnt` on your machine?
7. Encode $-6.5$ as an IEEE 754 single (sign, biased exponent, fraction).
8. When is `decimal` the right type despite its cost?
