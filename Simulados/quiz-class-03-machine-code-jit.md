---
quiz: "Class 03 — Machine Code, Calling Conventions and the JIT: concepts"
tags:
  isa-abi: "x86-64 registers, addressing and calling conventions"
  tiers: "Tiered compilation, OSR, PGO and reading disassembly"
  inline-devirt: "Inlining and devirtualisation"
---

## isa-abi

Q: On Windows x64, in which registers do the first four integer arguments of a static method arrive?
- rdi, rsi, rdx and rcx, in that order, with any further integer arguments passed on the stack
- x0 to x3, in that order, with the return address kept in a link register instead of the stack
- rax, rbx, rcx and rdx, in that order, with the caller reserving a red zone below the stack
- rcx, rdx, r8 and r9, in that order, with the caller reserving 32 bytes of shadow space
<!-- YW5zOjM= -->
> Windows x64 passes integer arguments in `rcx, rdx, r8, r9` and the caller reserves 32 bytes of shadow space. `rdi, rsi, rdx, rcx, r8, r9` is System V (Linux/macOS) — the tempting mix-up — and `x0`–`x7` with a link register is Arm64.
> Ref: rules/03_machine-code-jit.md, Key concepts (Procedures); CS:APP 3e §3.7

Q: In the Tier1 listing of an `int[]` sum, the load is `add eax, dword ptr [rcx+4*rdx+0x10]`, with the array in `rcx` and the index in `rdx`. What does the `0x10` offset account for?
- The 16 bytes of shadow space the caller reserves above the return address on Windows x64
- The array header: method-table pointer at offset 0, Length at 8, so elements begin at 16
- The alignment padding the JIT inserts so that every int element starts on a 16-byte boundary
- The size of the bounds check the JIT emits before every element access in the loop body
<!-- YW5zOjE= -->
> A .NET array is an object: a method-table pointer, then its `Length` (padded to 8 bytes on x64), then the elements. The element address is base $+\,i\cdot\text{size}$ plus that 16-byte header, all in one addressing-mode operand. Shadow space lives on the stack, not inside the array.
> Ref: rules/03_machine-code-jit.md, Key concepts (Arrays and ISA view); CS:APP 3e §3.8

Q: What does the x86-64 `lea` instruction do that makes the JIT use it for cheap arithmetic?
- It computes base plus index times scale without touching memory, so it doubles as an add
- It loads a value from memory and adds it to a register, fusing two instructions into one
- It performs the multiply on the vector unit, which sits idle during scalar integer code anyway
- It sets the flags from an address computation, so a later compare-and-branch can be skipped
<!-- YW5zOjA= -->
> `lea` evaluates an address expression $\text{Imm} + R[r_b] + R[r_i]\cdot s$ and stores the result in a register without any memory access, so it computes things like `x * 5` (`x + x*4`) in one instruction. Despite its name it loads nothing, which is the usual misreading.
> Ref: rules/03_machine-code-jit.md, Key concepts (ISA view); CS:APP 3e §3.5

## tiers

Q: A `DOTNET_JitDisasm` listing for your method shows no loop optimisations and many register spills. What should you check first?
- Whether the CPU supports AVX-512, since the JIT turns off register allocation without it
- Whether the method reads a static readonly field, since those always force spills in Tier1
- Whether the listing's header says Tier0, since with tiering on every tier gets printed
- Whether Roslyn optimised the IL, since the IL already fixes the final shape of every loop
<!-- YW5zOjI= -->
> With tiering on, `JitDisasm` prints every tier of a method, and Tier0 code is deliberately unoptimised. Read the Tier1 (or FullOpts) listing before judging the JIT. Roslyn does almost no optimisation; the JIT does the real work, so the IL does not decide the loop shape. `static readonly` fields actually help Tier1: they become constants.
> Ref: rules/03_machine-code-jit.md, Common pitfalls and Key concepts (Reading tools); Watson 2e ch 3

Q: What is on-stack replacement (OSR) for in the .NET runtime?
- Moving a method's stack frame to the heap when it captures locals in a closure or a lambda
- Moving a Tier0 method stuck in a long loop to optimised code in the middle of that loop
- Replacing an interface call with a direct call once a profile shows a single receiver type
- Replacing a large struct argument passed on the stack with a pointer to a caller-owned copy
<!-- YW5zOjE= -->
> A method that is called once but loops for a long time (a loop in `Main`, say) would never reach the Tier1 call-count threshold. OSR transitions it to optimised code mid-loop. Replacing an interface call after profiling is guarded devirtualisation, a different mechanism.
> Ref: rules/03_machine-code-jit.md, Key concepts (Tiered compilation); Watson 2e ch 3

Q: An interface-call loop is benchmarked under two BenchmarkDotNet jobs, the default and one with `DOTNET_TieredPGO=0`. The default job is much faster. What most likely explains the gap?
- PGO off also disables tiered compilation, so the second job measures only Tier0 code
- PGO off sends every call through the shadow-space path, which adds a stack write per call
- The default job runs ReadyToRun code, which is precompiled with full optimisation enabled
- An instrumented tier recorded the receiver types, and Tier1 used them to devirtualise the call
<!-- YW5zOjM= -->
> With Dynamic PGO (on by default since .NET 8), an instrumented tier records which concrete types reach the call site; Tier1 then emits a type guard, inlines the likely target and keeps the interface call as a fallback. `DOTNET_TieredPGO=0` removes only that profile — tiering itself stays on, so both jobs reach Tier1.
> Ref: rules/03_machine-code-jit.md, Key concepts (Tiered compilation and Devirtualization); Watson 2e ch 3

## inline-devirt

Q: Why can inlining a small method speed up its caller by much more than the saved `call` and `ret`?
- It exposes the callee's body to the caller's optimisations, such as constant propagation
- It moves the callee into a separate code region, so the instruction cache misses less often
- It lets the callee run at Tier1 while the caller stays at Tier0, mixing the best of both
- It removes the callee's GC info, so the runtime stops pausing at safepoints inside the loop
<!-- YW5zOjA= -->
> Once the body is in the caller, the JIT can propagate constants into it, remove bounds checks, and allocate registers across the former boundary — the main payoff. The callee's code is copied into the caller, not moved somewhere separate, and tiers apply per method body, not per inlined piece.
> Ref: rules/03_machine-code-jit.md, Key concepts (Inlining); Watson 2e ch 3

Q: A loop iterates over an `IShape[]` whose elements are all instances of `SealedCircle`, and calls `sh.Area()`. Why does marking `SealedCircle` as `sealed` not by itself let the JIT devirtualise this call?
- Sealed classes cannot implement interfaces, so the call goes through a dispatch stub anyway
- The JIT ignores sealed in Release builds and honours it only when tiered compilation is off
- The static type at the call site is IShape, so the JIT cannot tell which class is in the array
- Sealed affects only virtual methods inherited from a base class, never interface methods
<!-- YW5zOjI= -->
> Static devirtualisation needs the exact type at the call site; here the JIT sees only `IShape`, and any implementation could be in the array. `sealed` helps when the static type is the sealed class itself. In this lab setup it is PGO's type profile, not `sealed`, that enables guarded devirtualisation.
> Ref: rules/03_machine-code-jit.md, Key concepts (Devirtualization) and Code patterns; Watson 2e ch 3

Q: For `TotalArea<T>(T[] shapes) where T : IShape`, why does a struct `T` get a direct, inlinable call while a class `T` usually keeps an interface call?
- Structs cannot be null, so the JIT can skip the null check that otherwise blocks inlining
- Each value-type T gets its own specialised code, while reference types share one copy
- Structs are stored on the stack, so Roslyn resolves their method calls at compile time
- Class instantiations stay at Tier0 forever, since shared generic code never reaches Tier1
<!-- YW5zOjE= -->
> The JIT compiles a separate copy of the method for each value-type instantiation, so the call target is known and can be inlined. All reference-type instantiations share one canonical (`__Canon`) copy, so the call stays an interface call unless PGO guards it. The trade-off is more machine code per struct type.
> Ref: rules/03_machine-code-jit.md, Key concepts (Devirtualization) and Common pitfalls; Watson 2e ch 3

Q: Why move a `throw` out of a small hot method into a separate `[DoesNotReturn]` throw helper?
- A throw makes the method larger and less attractive to inline; the helper keeps it small
- A throw forces the method to stay at Tier0 forever, and the helper lets it reach Tier1
- The helper lets the CPU predict the throw as taken, which speeds up the common path
- A throw blocks bounds-check removal for the whole class unless it lives in another method
<!-- YW5zOjA= -->
> The JIT's inlining heuristics weigh IL size and treat methods containing `throw` or exception handling as less attractive. Moving the big, cold throw into a helper keeps the hot method small and inlinable. Methods that throw still tier up normally; the issue is inlining, not tiering.
> Ref: rules/03_machine-code-jit.md, Key concepts (Inlining) and Common pitfalls; Watson 2e ch 3
