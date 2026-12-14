# Unit 03 - Machine code, calling conventions and the JIT

> **Class** - 03 (deck: Aula/class-03/class-03-machine-code-jit.pdf; lab: Labs/lab-03-machine-code-jit/)
> **Main book** - CS:APP 3e §3.1-3.8 (machine-level representation: encodings, data movement, arithmetic, control, procedures, arrays); Watson 2e ch 3 (JIT Compilation)
> **Other refs** - Kusswurm 2e ch 1-3 (X86-64 Core Architecture, Core Programming); Fog OA §4 (ABI standards), OC §9 (Optimizations in the compiler); Fog *calling_conventions* §6 (Register usage), §7 (Function calling conventions); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 3 (How Environment Affects Performance, section Compilation: JIT and AOT), Ch. 7 (CPU-Bound Benchmarks, sections Registers and Stack, Inlining); Richter 4e ch 1 (The CLR's Execution Model); BOTR `clr-abi.md` <https://github.com/dotnet/runtime/tree/main/docs/design/coreclr/botr>; Toub, *Performance Improvements in .NET 10* (JIT section) <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-10/> and *in .NET 11* (Deabstraction) <https://devblogs.microsoft.com/dotnet/performance-improvements-in-net-11/>
> **Model course** - CMU 15-213 L3-6 (Machine Programming I-IV); Cornell CS 3410 wk 5-8 (ISA, RISC-V, calling convention); MIT 6.172 L4-5 (Assembly; C to Assembly), L9 (What Compilers Can and Cannot Do); Harvard CS 61 assembly unit + BinaryBomb

---
## Learning goals

- Read x86-64 (and recognize Arm64) JIT output: registers, addressing modes, `call`/`ret`, stack frames, bounds checks.
- Explain the platform calling conventions and the CLR's additions (`this`, hidden return buffer, generic context).
- Trace a method through the .NET tiers: Tier0 → instrumented → Tier1, plus OSR and Dynamic PGO.
- Predict when the JIT inlines and devirtualizes, and use `sealed`, generics over structs and PGO to get it.
- Produce disassembly with `DOTNET_JitDisasm` and `[DisassemblyDiagnoser]`, and connect each instruction to a C# line.

## Key concepts

**ISA view** (CS:APP §3.2-3.5). x86-64 has 16 general-purpose 64-bit registers (`rax`…`r15`, with 32/16/8-bit views), `rip`, flags, and 16 (AVX-512: 32) vector registers `xmm/ymm/zmm`. Memory operands use $\text{Imm}(r_b, r_i, s) = \text{Imm} + R[r_b] + R[r_i]\cdot s$, $s \in \{1,2,4,8\}$, which is how array indexing `a[i]` becomes one instruction. `lea` computes such an address without memory access and is used for cheap arithmetic. Arm64: 31 GPRs `x0`-`x30`, load/store architecture, fixed 4-byte instructions.

**Control** (CS:APP §3.6). Comparisons set flags; `jcc` branches on them; `cmovcc`/`csel` select without branching (unit 05). Loops become a test at the bottom (`jump-to-middle` or guarded-do forms).

**Procedures** (CS:APP §3.7). `call` pushes the return address; the callee sets up a frame, saves callee-saved registers it uses, and restores them before `ret`.
- **System V AMD64 (Linux/macOS):** integer args in `rdi, rsi, rdx, rcx, r8, r9`; FP args in `xmm0-7`; return in `rax`/`xmm0`.
- **Windows x64:** integer args in `rcx, rdx, r8, r9`; FP in `xmm0-3`; the caller reserves 32 bytes of shadow space.
- **Arm64 (AAPCS64):** args in `x0-x7` / `v0-v7`.
- **CLR additions** (BOTR `clr-abi.md`): `this` is the first argument; large struct returns use a hidden return-buffer pointer; shared generic code over reference types receives a hidden generic-context argument; managed code keeps GC info so the runtime can find live references at safepoints.

**Arrays** (CS:APP §3.8). Element address $= \text{base} + i \cdot \text{size}$. A .NET array also stores its length in the object, and every unproven access gets a bounds check: `cmp idx, len; jae THROW`.

**Execution pipeline in .NET** (Richter ch 1, Watson ch 3). C# → IL (Roslyn) → native code by RyuJIT at first call (or ahead of time: ReadyToRun, Native AOT; unit 14). JIT phases: import IL → inline → morph → SSA and value numbering (CSE, range checks, loop opts) → register allocation (LSRA) → emit.

**Tiered compilation.**
- **Tier0**: quick JIT, minimal optimization, short compile time.
- After a call-count threshold, the method is queued for a **Tier1** rejit with full optimization; call sites are patched.
- **OSR (on-stack replacement):** a Tier0 method stuck in a long loop is transitioned to optimized code in the middle of the loop.
- **Dynamic PGO** (on by default since .NET 8): an instrumented tier records which concrete types reach virtual/interface call sites and which branches are taken; Tier1 uses it.
- Knobs (environment variables): `DOTNET_TieredCompilation=0`, `DOTNET_TieredPGO=0`, `DOTNET_TC_QuickJitForLoops`, `DOTNET_ReadyToRun=0`.

**Inlining.** Replaces a call by the callee's body: removes call overhead and, more importantly, exposes the body to the caller's optimizations (constant propagation, bounds-check removal, register allocation). The JIT inlines small, non-virtual callees by heuristics (IL size, profitability); it will not inline through a virtual call it cannot resolve, and methods with `throw` or exception handling are less attractive. `[MethodImpl(MethodImplOptions.AggressiveInlining)]` raises the priority; `NoInlining` forbids it.

**Devirtualization.** A virtual or interface call is two dependent loads (object → MethodTable → slot) plus an indirect call that also blocks inlining. The JIT devirtualizes when it knows the exact type:
- the class or method is `sealed`, or the type is known from `new` in the same method;
- the call is in a generic method instantiated over a **struct** (each value-type instantiation gets its own code, so `T.Method()` is a direct call; reference-type instantiations share code via `__Canon`);
- **guarded devirtualization (GDV)** from PGO: `if (obj.GetType() == typeof(Likely)) { inlined body } else { virtual call }`.

**Deabstraction (.NET 10/11).** Toub's posts describe the JIT removing abstraction cost: escape analysis that can stack-allocate objects that do not escape, and devirtualizing interface calls on arrays and enumerators. Read the posts for the current list; verify in your own disassembly before relying on it.

**Reading tools.**
- `DOTNET_JitDisasm="Method"` (works with the shipping runtime since .NET 7) prints the code for every tier; `DOTNET_JitDisasmSummary=1` lists every method jitted and at which tier; `DOTNET_JitStdOutFile=path` redirects it.
- `[DisassemblyDiagnoser(maxDepth: 2, printSource: true)]` exports the final (Tier1) code from a BDN run.
- `static readonly` fields are constants to Tier1 code (the class is initialized before Tier1 compiles), so branches on them fold away.

## Common pitfalls

- Reading Tier0 disassembly and concluding the JIT is bad; look for the `Tier1` (or `FullOpts`) listing.
- Measuring PGO effects with too few calls: the method never leaves Tier0 in a short `Stopwatch` test.
- Putting `AggressiveInlining` everywhere: code growth hurts the I-cache (unit 14) and may not inline anyway.
- Interfaces over hot small methods with many implementations at one call site (megamorphic): GDV guesses one or a few types; the rest still pay the indirect call.
- Generic code over reference types expecting struct-like specialization: shared `__Canon` code may need a runtime lookup.
- `throw` inside a hot small method prevents inlining; move it to a `[DoesNotReturn]` throw helper.
- Comparing JIT output across runtimes without stating the version: .NET 8, 10 and 11 differ visibly.

## Code patterns

Lab setup: one interface call site, three variants:

```csharp
public interface IShape { double Area(); }
public class Circle : IShape { public double R; public double Area() => Math.PI * R * R; }
public sealed class SealedCircle : IShape { public double R; public double Area() => Math.PI * R * R; }

static double SumAreas(IShape[] shapes)
{
    double s = 0;
    foreach (IShape sh in shapes) s += sh.Area();   // indirect call unless devirtualized
    return s;
}
```

Turning PGO off for one BDN job, to compare against the default:

```csharp
using BenchmarkDotNet.Configs;
using BenchmarkDotNet.Jobs;

[Config(typeof(PgoConfig))]
[DisassemblyDiagnoser(maxDepth: 2)]
public class DispatchBenchmarks
{
    private class PgoConfig : ManualConfig
    {
        public PgoConfig()
        {
            AddJob(Job.Default.WithId("PGO on"));
            AddJob(Job.Default.WithId("PGO off")
                .WithEnvironmentVariables(new EnvironmentVariable("DOTNET_TieredPGO", "0")));
        }
    }
    // [Benchmark] methods ...
}
```

Struct-constrained generic: a direct call, no boxing, inlinable:

```csharp
static double SumAreas<T>(T[] shapes) where T : struct, IShape
{
    double s = 0;
    for (int i = 0; i < shapes.Length; i++) s += shapes[i].Area();  // constrained call
    return s;
}
```

Throw helper to keep the hot path inlinable:

```csharp
static int Get(int[] a, int i)
{
    if ((uint)i >= (uint)a.Length) ThrowIndex();
    return a[i];                                   // check above lets the JIT drop its own
}
[DoesNotReturn] static void ThrowIndex() => throw new ArgumentOutOfRangeException("i");
```

Disassembly from the command line (PowerShell):

```powershell
$env:DOTNET_JitDisasm = "SumAreas"; $env:DOTNET_JitStdOutFile = "jit.txt"
dotnet run -c Release
```

## Self-check questions

1. Under Windows x64, where are the first four integer arguments of `static long F(long a, long b, long c, long d, long e)`, and where is `e`?
2. Which instructions make up an array bounds check, and name two loop shapes that let the JIT remove it.
3. Describe what Tier0, the instrumented tier, Tier1 and OSR each do, and which environment variable disables Dynamic PGO.
4. Why does `sealed` help even when the call site already sees only one type at run time?
5. What does guarded devirtualization emit when the profile shows 90% `Circle` and 10% `Square`?
6. Why does `SumAreas<T>` over a struct produce a direct call, while the same generic over a class may not?
7. Why can inlining a small method speed up its caller by much more than the saved `call`/`ret`?
8. You read a `DOTNET_JitDisasm` listing with no loop unrolling and many spills. What should you check first?
