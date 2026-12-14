---
quiz: "Class 03 — Machine Code, Calling Conventions and the JIT: concepts"
tags:
  foundations: "Foundations: object layout and the calling convention"
  isa-abi: "Addressing, lea and the CLR's hidden arguments"
  tiers: "Tiers, PGO, bounds checks and reading the listing"
  inline-devirt: "Inlining and devirtualisation"
---

## foundations

Q: On x64, a .NET `int[]` reference `a` points at the object's MethodTable pointer. Which addresses does the JIT use for `a.Length` and `a[i]`, and why can `a[i]` be one memory operand?
- `Length` at $a+4$ and `a[i]` at $a+8+4i$, since the MethodTable pointer is 4 bytes and the elements follow it unpadded
- `Length` at $a-8$ and `a[i]` at $a+4i$, since the header sits before the reference and the data start at the reference
- `Length` at $a+8$ and `a[i]` at $a+16+4i$: an 8-byte MethodTable pointer, then `Length` padded to 8; scale 4 is encodable
- `Length` at $a+8$ and `a[i]` at $a+16+4i$, but scale 4 is not encodable, so the JIT always computes $4i$ with a shift first
<!-- YW5zOjI= -->
> Every object starts with an 8-byte MethodTable pointer (offset 0); an array then stores its 4-byte `Length` at offset 8, and padding keeps the elements 8-aligned from offset 16. Elements are contiguous, so $\mathrm{addr}(a[i]) = a + 16 + w\,i$. With $w \in \{1,2,4,8\}$ that is one operand, `[rcx+4*rdx+0x10]`; the Tier-1 `SumLen` even turns it into a walking pointer.
> Ref: Aula/class-03 deck, "Proposition: where a[i] lives", "From the proposition to the listing"; rules/03_machine-code-jit.md, Key concepts (Arrays and ISA view); CS:APP 3e §3.8

Q: `static long F(long a, long b, long c, long d, long e)` is called on Windows x64 and is not inlined. Where is `e` when `F` starts executing?
- At `[rsp+0x28]`: the return address at `[rsp]`, then the caller's 32-byte shadow space for `a`–`d`, then `e`
- In `r10`, since Windows x64 passes the first five integer arguments in `rcx`, `rdx`, `r8`, `r9` and `r10`
- At `[rsp+0x08]`: the return address is at `[rsp]` and stack arguments follow it with no space reserved between
- At `[rsp+0x20]`: the caller reserves 32 bytes of shadow space starting at `[rsp]`, and `e` follows right after it
<!-- YW5zOjA= -->
> Windows x64 passes four integer arguments in `rcx, rdx, r8, r9`, and the caller reserves 32 bytes of shadow space for them. `call` pushes the 8-byte return address, so at entry the shadow space is `[rsp+0x08]`–`[rsp+0x27]` and the first stack argument is at $8+32 = 40 =$ `0x28`. System V (Linux/macOS) would pass all five in registers (`rdi rsi rdx rcx r8`).
> Ref: Aula/class-03 deck, "Windows x64: where is the fifth argument? (L03 Q6)", "The three conventions you will meet"; rules/03_machine-code-jit.md, Key concepts (Procedures); CS:APP 3e §3.7

## isa-abi

Q: What does the x86-64 `lea` instruction do that makes the JIT use it for cheap arithmetic?
- It loads a value from memory and adds it to a register, fusing two instructions into one
- It computes base plus index times scale without touching memory, so it doubles as an add
- It performs the multiply on the vector unit, which sits idle during scalar integer code anyway
- It sets the flags from an address computation, so a later compare-and-branch can be skipped
<!-- YW5zOjE= -->
> `lea S, D` writes the effective address $\text{Imm} + R[r_b] + R[r_i]\cdot s$ into a register without any memory access and without touching the flags. With $r_b = r_i = x$ it computes $2x, 3x, 5x, 9x$ in one instruction (`Mul9`), and `lea rax, [rcx+r9]` is an add plus a move. $q + 3p$ needs two instructions, because there is no scale 3. Despite its name it loads nothing.
> Ref: Aula/class-03 deck, "lea: arithmetic with the address unit"; rules/03_machine-code-jit.md, Key concepts (ISA view); CS:APP 3e §3.5

Q: `static Big MakeBig(long a)` returns `struct Big { long A, B, C; }` (24 bytes) and is not inlined. In its Windows x64 listing the declared argument `a` arrives in `rdx`, not `rcx`. Why?
- Windows x64 passes 64-bit integers starting from `rdx`, keeping `rcx` for 32-bit values and for loop counters
- `rcx` carries a hidden `this` pointer, which the CLR passes to every method, static or instance, as argument zero
- The struct is returned in `rcx:rdx:r8`, so the JIT moves the argument out of the way into the next free register
- The caller passes a pointer to a buffer it owns in `rcx`; the callee fills it and returns that address in `rax`
<!-- YW5zOjM= -->
> A struct too large for `rax` uses a hidden return buffer: the caller owns the space and passes its address as the first argument, so every declared argument shifts by one register. The CLR adds two more hidden arguments of this kind: `this` for instance methods and the generic context for shared `__Canon` code. Static methods get no `this`. Returning large structs by value costs stores and loads through memory; inlining often removes the buffer.
> Ref: Aula/class-03 deck, "The CLR's additions to the platform ABI", "Hidden return buffer: returning a 24-byte struct", "Pitfalls (1/3): reading the wrong code"; rules/03_machine-code-jit.md, Key concepts (Procedures)

## tiers

Q: A `DOTNET_JitDisasm` listing for your method shows no loop optimisations and many register spills. What should you check first?
- Whether the CPU supports AVX-512, since the JIT turns off register allocation without it
- Whether the method reads a static readonly field, since those always force spills in Tier1
- Whether the listing's header says Tier0, since with tiering on every tier gets printed
- Whether Roslyn optimised the IL, since the IL already fixes the final shape of every loop
<!-- YW5zOjI= -->
> With tiering on, `JitDisasm` prints every tier of a method; read the last listing whose header says `Tier1` (or `FullOpts`). Tier0 keeps every local in the frame (`[rbp-...]`), keeps the bounds check and adds PGO counters and an OSR patchpoint: 161 bytes against 24 at Tier1 for `SumLen`. Roslyn does almost no optimisation, and `static readonly` fields help Tier1 (they become constants).
> Ref: Aula/class-03 deck, "What Tier0 code looks like", "Getting the JIT's output", "Pitfalls (1/3): reading the wrong code"; rules/03_machine-code-jit.md, Common pitfalls

Q: On .NET 10 (optimised code), `static int SumN(int[] a, int n) { int s = 0; for (int i = 0; i < n; i++) s += a[i]; return s; }`. What did the listing show about the bounds check?
- The JIT cloned the loop: one guard (`a` not null, `Length >= n`) selects a check-free copy; the other copy keeps it
- The check stays on every iteration, because `n` is not `a.Length` and the JIT cannot relate the two values at all
- The check is gone everywhere, because the JIT trusts the caller (`n` at most `a.Length`) and emits no test at all
- The check is hoisted into one test of `n` against `Length` that throws before the loop starts if `n` is too large
<!-- YW5zOjA= -->
> Loop cloning: a one-time guard picks a copy of the loop without checks; the slow copy keeps them so that an out-of-range `n` throws at the right iteration, after the earlier elements were read (throwing before the loop, as in the last option, would change behaviour). The same deck observed no check at all in `SumPairs` (`i < a.Length - 1` proves `i + 1 < a.Length` on .NET 10) and one check at `AsSpan` for a span slice.
> Ref: Aula/class-03 deck, "Worked example 6 (L03 Q9): where does the bounds check survive? — problem", "Worked example 6: SumN — the JIT clones the loop"; rules/03_machine-code-jit.md, Key concepts (Arrays; Deabstraction (.NET 10/11))

Q: An interface-call loop over an `IShape[]` of `Circle` is benchmarked under two BenchmarkDotNet jobs, the default and one with `DOTNET_TieredPGO=0`. The default job is much faster (Ratio 0.41 on the course machine). What explains the gap?
- PGO off also disables tiered compilation, so the second job measures only Tier0 code
- PGO off sends every call through the shadow-space path, which adds a stack write per call
- The default job runs ReadyToRun code, which is precompiled with full optimisation enabled
- An instrumented tier recorded the receiver types, and Tier1 used them to devirtualise the call
<!-- YW5zOjM= -->
> With Dynamic PGO (default since .NET 8) instrumented Tier0 records the receiver types at the call site; Tier1 emits a MethodTable compare, the inlined `Circle.Area` body and the original interface call as fallback. `DOTNET_TieredPGO=0` removes only that profile; tiering stays on, so both jobs reach Tier1. Sealed and struct sites were already direct and stayed near Ratio 1; a mixed array of three types gained less (0.67).
> Ref: Aula/class-03 deck, "GDV in the listing: IShape[] of Circle, PGO on", "Measured: dispatch variants, PGO on vs. off"; rules/03_machine-code-jit.md, Key concepts (Tiered compilation and Devirtualization)

## inline-devirt

Q: `Get(a, i)` tests `(uint)i >= (uint)a.Length` and calls a `[DoesNotReturn]` helper `ThrowIndex()`; `GetThrowInline` throws `new ArgumentOutOfRangeException` in its own body. On .NET 10 both are inlined into callers that pass the constants 3 and 5. What does the helper version still buy?
- It lets the JIT inline `Get` at all: a method that contains `throw` is never inlined, so the other stays a call
- A small hot path: each inlined copy of the throwing version carries allocate, construct and throw (152 vs 37 bytes)
- It removes the bounds check from both copies (the throwing version keeps it, as the throw is a side effect)
- It makes the throw path predicted as taken, so the CPU fetches the exception object ahead of the common path
<!-- YW5zOjE= -->
> Both versions were inlined, so inlining is not the difference: the caller `UseGetThrow` is 152 bytes because every copy carries the exception allocation and constructor, while `UseGet` stays at 37 with one shared cold `call`. Inlining paid off in both: your unsigned test dominates the access, so the JIT dropped its own check, and the constant indices folded into displacements (`0x1C`, `0x24`). A call's price is mostly the optimisations it blocks.
> Ref: Aula/class-03 deck, "Worked example (L03 Q10): the throw helper — problem", "Worked example (L03 Q10): steps and answer", "Inlining: definition and why it matters"; rules/03_machine-code-jit.md, Key concepts (Inlining)

Q: A loop iterates over an `IShape[]` whose elements are all instances of `SealedCircle`, and calls `sh.Area()`. Why does marking `SealedCircle` as `sealed` not by itself let the JIT devirtualise this call?
- Sealed classes cannot implement interfaces, so the call goes through a dispatch stub anyway
- The JIT ignores sealed in Release builds and honours it only when tiered compilation is off
- The static type at the call site is IShape, so the JIT cannot tell which class is in the array
- Sealed affects only virtual methods inherited from a base class, never interface methods
<!-- YW5zOjI= -->
> Static devirtualisation needs the exact type at the call site: a `sealed` static type, an exact type from a visible `new`, or a value-type instantiation. Here the JIT sees only `IShape`; any implementation could be in the array. Over a `SealedCircle[]` the same loop has no call at all ($\pi$ hoisted, one load of `R`). Through `IShape[]` only Dynamic PGO's guard helps — a "sealed vs. open" benchmark through the interface measures nothing about `sealed`.
> Ref: Aula/class-03 deck, "Devirtualisation: when the target is known statically", "Static devirtualisation in the listing: SealedCircle[]", "Pitfalls (2/3): devirtualisation myths"; rules/03_machine-code-jit.md, Key concepts (Devirtualization)

Q: For `TotalArea<T>(T[] shapes) where T : IShape`, why does a struct `T` get a direct, inlinable call while a class `T` usually keeps an interface call?
- Structs cannot be null, so the JIT can skip the null check that otherwise blocks inlining
- Each value-type T gets its own specialised code, while reference types share one copy
- Structs are stored on the stack, so Roslyn resolves their method calls at compile time
- Class instantiations stay at Tier0 forever, since shared generic code never reaches Tier1
<!-- YW5zOjE= -->
> The JIT compiles a separate copy per value-type instantiation (the listing is named `[SCircle]`), so the target is known and inlined; the structs sit inline in the array, with no pointer to chase and no guard. All reference-type instantiations share one `__Canon` body that receives a hidden generic context, so the call stays an interface call unless PGO guards it. The price of specialisation is more machine code per struct type.
> Ref: Aula/class-03 deck, "Generics: one copy per value type", "Generics: the trade-off", "Hidden generic context: shared code for reference types"; rules/03_machine-code-jit.md, Key concepts (Devirtualization)
