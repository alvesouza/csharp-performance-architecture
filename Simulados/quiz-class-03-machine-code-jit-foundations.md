---
quiz: "Class 03 — Machine Code, Calling Conventions and the JIT: foundations"
tags:
  foundations: "Foundations: where the code that runs comes from"
  formal-setup: "The machine model: addressing, dispatch, frames"
  conditions: "When the JIT may devirtualise and when it pays"
  assumptions: "Assumptions behind a JIT result and what each buys"
  formal-results: "Stating the tiering and inlining rules"
  empirics: "Measuring it: disassembly, tiers, PGO jobs"
---

## foundations

Q: A developer opens a hot method's IL in a decompiler to check whether an interface call was devirtualised and inlined. Why is that the wrong artefact under the course's model of the .NET toolchain?
- IL is fine for this, since Roslyn devirtualises and inlines in Release builds and the JIT only allocates registers afterwards
- IL is fine for this, as long as the build is Release, since the JIT translates each IL instruction to a fixed machine sequence
- IL is the wrong artefact only on Arm64, since there the JIT re-optimises the IL, while on x64 it copies Roslyn's decisions
- Roslyn emits IL close to the source; inlining and devirtualisation happen in the JIT, so only machine code shows them
<!-- YW5zOjM= -->
> The pipeline is C# to IL (Roslyn, almost no optimisation) to machine code (RyuJIT at run time, or ahead of time). The JIT does the real work, using knowledge of the actual CPU and, with Dynamic PGO, of the run-time type profile, none of which exists when the IL is built. So the only reliable view of cost is the emitted machine code, and the IL of a devirtualised call still shows `callvirt`.
> Ref: rules/03_machine-code-jit.md, Key concepts (Execution pipeline in .NET); Aula/class-03 deck, "Motivation: what you write is not what runs"; Richter 4e ch 1

Q: Someone writes "the JIT emits a single `popcnt` and no bounds check for this loop". Under the course's model, what must accompany such a statement before it is a checkable claim?
- The C# language version and the build configuration, since these two fix the IL and the IL fixes the machine code
- The runtime version, the CPU and ISA it ran on, and the tier the listing came from, since each one changes the code
- The IL size of the method and the number of locals, since the JIT's heuristics read only these two inputs to decide
- The operating system alone, since Windows and Linux use different calling conventions and so different instructions
<!-- YW5zOjE= -->
> The same IL becomes different machine code depending on the runtime release (.NET 8, 10 and 11 differ visibly), the hardware (x64 or Arm64, which ISA extensions exist) and the tier (Tier0 is barely optimised). A listing without those three is not reproducible, which is why the lab asks for the CPU model and .NET version. The OS changes argument registers but not whether a check or an intrinsic is emitted.
> Ref: rules/03_machine-code-jit.md, Common pitfalls; Aula/class-03 deck, "Pitfalls (1/3): reading the wrong code", "Threats to validity for JIT experiments", "Lab brief"

## formal-setup

Q: An x86-64 memory operand computes $\text{Imm} + R[r_b] + R[r_i]\cdot s$ with scale $s \in \{1,2,4,8\}$. For `a[i]` on a .NET array whose elements are $k$ bytes, when can the load be one memory operand?
- When $k \in \{1,2,4,8\}$: base is the array, index is `i`, scale is $k$, and the displacement skips the array header
- For every $k$, since the displacement $\text{Imm}$ can absorb any element size that is not one of the four scales
- Only when $k = 1$, since the scale factor multiplies the base register and not the index register of the operand
- For every $k$ up to the 64-byte cache line, since the hardware splits a larger scale into two internal additions
<!-- YW5zOjA= -->
> The element address is $\text{base} + \text{header} + i\cdot k$. The scale multiplies the index register and can only be 1, 2, 4 or 8, so `byte`, `short`, `int`/`float` and `long`/`double`/references index in one operand; a 12- or 16-byte struct needs an extra `lea`, shift or multiply to scale `i` first. The displacement is a constant, so it cannot depend on `i`.
> Ref: rules/03_machine-code-jit.md, Key concepts (ISA view; Arrays); Aula/class-03 deck, "Definition: operand forms", "Proposition: where a[i] lives"; CS:APP 3e §3.4.1

Q: The JIT could not devirtualise the call `obj.Area()` on a non-sealed class. Which sequence describes what the x64 code does on every call?
- Read the slot address from the object header, then make a direct `call` to an address that Tier1 patches into the code
- Look up the method name in the type's metadata on each call, then make a direct `call` to the address it returns
- Load the method-table pointer from the object, load the slot from that table, then make an indirect `call` through it
- Make a direct `call` to a stub that tests the object against every derived type in turn until one of them matches
<!-- YW5zOjI= -->
> A virtual call is two dependent loads (object to method table, method table to vtable slot) followed by an indirect branch, which the predictor must guess. The target is unknown at compile time, so the callee cannot be inlined: that, more than the loads, is the cost. There is no name lookup at call time, and the object header does not hold code addresses.
> Ref: rules/03_machine-code-jit.md, Key concepts (Devirtualization); Aula/class-03 deck, "Virtual dispatch: the mechanism", "Interface dispatch: through a dispatch cell"

## conditions

Q: Without any profile data, which of these call sites can the JIT turn into a direct call to `Circle.Area`, where `Circle` is a non-sealed class with a virtual `Area()`?
- A parameter declared as `Circle` (not `IShape`), because the declared type fixes which override runs at that call site
- A field of type `IShape` that the constructor always sets to a `Circle`, because the assignment is visible in the class
- A local created with `var c = new Circle();` in the same method, because the exact type is known from the allocation
- An `IShape` parameter that only ever receives a `Circle` at run time, because the JIT sees every caller in the process
<!-- YW5zOjI= -->
> Static devirtualisation needs proof of the exact type: a `sealed` class or method, an allocation the JIT can see (`new Circle()` in the same method), or a struct receiver or struct generic instantiation. A parameter of type `Circle` may hold a subclass that overrides `Area`, a field may be reassigned, and "only ever receives a `Circle`" is a run-time observation, which only Dynamic PGO can use, as a guarded test rather than a proof.
> Ref: rules/03_machine-code-jit.md, Key concepts (Devirtualization); Aula/class-03 deck, "Devirtualisation: when the target is known statically", "Worked example 5: answer and interpretation"

Q: Guarded devirtualisation emits `if (obj.GetType() == typeof(Circle)) { inlined body } else { obj.Area(); }`, which is correct for every mix of types. Under which condition does it pay off?
- Only when `Circle` is sealed, since without `sealed` the type test is not a legal replacement for the virtual call
- Whenever the array holds at least one `Circle`, since a single hit already repays the cost of the type test
- Only when tiering is disabled, since the profile is then gathered at Tier1 where the guard is cheaper to evaluate
- When the profile is dominated by the guessed type, so the guard is predictable and the inlined path usually runs
<!-- YW5zOjM= -->
> The fallback keeps the virtual call, so the transform never changes behaviour; its benefit depends on the type mix. With one dominant type the compare is predictable and the hot path is the inlined body. At a megamorphic site the guess often misses, and the remaining types still pay the type test plus the indirect call. The guard compares the exact type, so it is legal whether or not the class is sealed, and PGO needs tiering to collect its profile.
> Ref: rules/03_machine-code-jit.md, Key concepts (Devirtualization), Common pitfalls; Aula/class-03 deck, "Guarded devirtualisation (GDV): the idea", "GDV with a mixed profile"

## assumptions

Q: Tier1 code folds `if (Config.Verbose)` away when `Verbose` is a `static readonly bool`. Which assumption buys that, and when does it fail?
- That the class is initialised before Tier1 compiles; code optimised before the static constructor runs keeps the branch
- That the field is never read by reflection; one reflective read makes the JIT keep the branch in every tier of the code
- That the value is a compile-time constant; Roslyn substitutes it into the IL, so it fails only if the field is non-public
- That the method is inlined into its caller; when it is not inlined, every read of the field goes through a memory load
<!-- YW5zOjA= -->
> A `static readonly` field is fixed after the static constructor runs, so the JIT can treat its current value as a constant only if the class is already initialised when it compiles. Tiering arranges that: Tier1 compiles after the code has run. Code compiled fully optimised on first call (tiering off, for example) may run before initialisation and keeps the test. Roslyn does not substitute `static readonly` values; that is what `const` does.
> Ref: rules/03_machine-code-jit.md, Key concepts (Reading tools); Aula/class-03 deck, "Tiered compilation as a state machine"; Watson 2e ch 3

Q: A benchmark fills its `IShape[]` with a single concrete type and finds that Dynamic PGO makes the interface loop many times faster. Which assumption must hold for that ratio to describe production?
- That the production array is also sorted by type, since PGO uses the order of the elements and not the mix of the types
- That production reaches the call site with a similar type mix, since the guard pays only when one type dominates
- That production runs with the same number of cores, since PGO data are gathered per core and merged at the Tier1 rejit
- That production also runs the method at least once, since PGO is applied at the first call and kept for the process
<!-- YW5zOjE= -->
> Guarded devirtualisation guesses the types the profile saw. A monomorphic benchmark is its best case; a real polymorphic workload makes the guard miss and falls back to the indirect call, so the speed-up shrinks. That is why the lab varies the mix (1, 2, 4 types). Order of elements affects branch prediction but is not what PGO records, and the profile is per method, gathered before Tier1, not at the first call.
> Ref: rules/03_machine-code-jit.md, Common pitfalls; Aula/class-03 deck, "GDV with a mixed profile", "Threats to validity for JIT experiments", "Pitfalls (2/3): devirtualisation myths"

## formal-results

Q: Which statement of what `[MethodImpl(MethodImplOptions.AggressiveInlining)]` and `NoInlining` guarantee is correct and complete?
- `AggressiveInlining` inlines the method at every call site, for every caller; `NoInlining` only lowers the priority of it
- `AggressiveInlining` raises the priority at every call site, but the JIT may still refuse; `NoInlining` always forbids it
- `AggressiveInlining` inlines at every call site, including virtual ones; `NoInlining` forbids inlining only at Tier1
- `AggressiveInlining` affects only Tier0 code; at Tier1 the JIT applies its heuristics and ignores the attribute
<!-- YW5zOjE= -->
> `AggressiveInlining` is a strong hint: it lifts the size heuristics, but the JIT can still refuse, for example at a virtual call it cannot resolve or when the callee has constructs it cannot inline. `NoInlining` is a hard rule, which is why throw helpers use it. Tier0 does not inline at all, and a virtual call is never inlined before it is devirtualised.
> Ref: rules/03_machine-code-jit.md, Key concepts (Inlining); Aula/class-03 deck, "Inlining: definition and why it matters", "Pitfalls (2/3): devirtualisation myths"

Q: Which statement of tiered compilation, as it runs by default in .NET 8 and later on x64 and Arm64, is correct and complete?
- Every method is compiled once, fully optimised, on its first call; tiering only decides when that compile happens
- A method starts in Tier0 and switches to Tier1 on the very next call after the threshold, compiled on the calling thread
- A method without precompiled code starts in Tier0 and is rejitted at Tier1 after a call-count threshold, in the background
- A method that contains a loop skips Tier0 and is compiled fully optimised on its first call, so it never needs OSR
<!-- YW5zOjI= -->
> Tier0 is a quick, barely optimised compile; once the call count passes a threshold the method is queued for a Tier1 rejit on a background thread, with Dynamic PGO data, and call sites are patched when it is ready. Until then calls keep running Tier0 code. Methods with loops also start at Tier0, and OSR moves a long-running loop to optimised code mid-loop; "skip Tier0 for loops" was the old default before OSR.
> Ref: rules/03_machine-code-jit.md, Key concepts (Tiered compilation); Aula/class-03 deck, "Tiered compilation as a state machine", "Observed tier history (L03 Q7)"; Watson 2e ch 3

## empirics

Q: The lab asks you to show guarded devirtualisation in the PGO-on job. Which evidence demonstrates it?
- The first listing printed by `DOTNET_JitDisasm` for the loop, since the first compile already uses the type profile
- A `DOTNET_JitDisasmSummary` line saying the method reached Tier1, since reaching Tier1 implies devirtualisation
- A `Stopwatch` timing of 1000 calls with PGO on and off, since a faster loop shows the call was devirtualised
- The `[DisassemblyDiagnoser]` listing with a method-table compare, the inlined body and the fallback call, plus a ratio
<!-- YW5zOjM= -->
> GDV leaves a signature in the optimised code: a compare of the object's method-table pointer against a constant, the inlined `Area` body on the hit path, and an indirect call on the miss path; the diagnoser shows the code that ran in the measured iterations, and the ratio against the PGO-off job shows what it bought. The first `JitDisasm` listing is Tier0, reaching Tier1 does not imply GDV, and a short `Stopwatch` run may never leave Tier0.
> Ref: rules/03_machine-code-jit.md, Key concepts (Reading tools); Aula/class-03 deck, "GDV in the listing: IShape[] of Circle, PGO on", "Measured: dispatch variants, PGO on vs. off", "Lab brief"

Q: A colleague times 20 calls of a method with `Stopwatch`, once with `DOTNET_TieredPGO=0` and once without, finds no difference, and concludes that PGO does nothing for it. What is the main threat to that conclusion?
- With so few calls the method likely never left Tier0, so both runs timed unoptimised code that PGO had not touched
- `Stopwatch` cannot resolve times below one millisecond, so any difference under that is rounded away in both runs
- `DOTNET_TieredPGO=0` is ignored unless tiering is also disabled, so both runs actually used PGO-optimised code
- Twenty calls are too many: PGO profiles only the first few calls, so the later calls dilute the measured effect
<!-- YW5zOjA= -->
> Dynamic PGO acts at the Tier1 rejit, which happens only after a call-count threshold and a background compile. A short test times Tier0 (instrumented) code in both settings, so it cannot see PGO's effect: measure in steady state, which is what BenchmarkDotNet's warm-up gives, with the two settings as two jobs. `Stopwatch` has sub-microsecond resolution, and the environment variable works with tiering on.
> Ref: rules/03_machine-code-jit.md, Common pitfalls; Aula/class-03 deck, "Pitfalls (3/3): changing the runtime to win a benchmark", "BenchmarkDotNet methodology: what it does for you"
