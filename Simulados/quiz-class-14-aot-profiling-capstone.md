---
quiz: "Class 14 — Whole-program Performance: Linking, Startup, AOT and Profiling: concepts"
tags:
  foundations: "Foundations: startup terms, the AOT/JIT break-even and sampling error"
  linking: "Linking, method stubs and tiered JIT"
  aot: "Native AOT and trimming"
  profiling: "Sampling profilers and choosing what to fix"
---

## foundations

Q: A run does work that takes $W$ seconds in JIT steady state. Startup is $s_J$ under the JIT and $s_A < s_J$ under Native AOT, and AOT's steady state is slower by a fraction $\delta > 0$. When is the AOT build faster end to end?
- When $W > (s_J - s_A)/\delta$, since the startup gain compounds over the whole run, so the longest runs favour AOT most
- When $W < (s_J - s_A)/\delta$, since AOT saves $s_J - s_A$ once but loses $\delta W$, which grows with the work done
- When $W < \delta\,(s_J - s_A)$, since the startup gap must be scaled by the throughput loss before it is compared
- Always, since $s_A < s_J$ and the two steady states converge once both builds have tiered their hot code up to tier 1
<!-- YW5zOjE= -->
> $T_J = s_J + W$ and $T_A = s_A + (1+\delta)W$, so $T_A < T_J \iff \delta W < s_J - s_A$, i.e. $W < W^* = (s_J - s_A)/\delta$; if $\delta \le 0$ AOT always wins. With the deck's observed $s_J - s_A \approx 200$ ms and an assumed $\delta = 10\%$, $W^* = 2$ s. The JIT's warm-up acts like extra startup, which favours AOT for medium runs; AOT has no tier 1 to converge to. Both quantities are measurable, which turns "AOT for CLI tools" into a calculation.
> Ref: Aula/class-14 deck, "Proposition: the AOT/JIT break-even", "Break-even, with numbers — and which ones are assumptions", "Worked example 7: steps and answer"; rules/14_aot-profiling-capstone.md, Key concepts (Native AOT)

Q: A profiler takes $n$ independent samples of a busy thread; a function's true share of time is $p$, and it appears in $X$ of the samples. What is the standard error of the estimate $\hat p = X/n$, and what follows for profiling?
- $\sqrt{p/n}$, so a share is known to within about $\pm p$ after any run, and a rarely sampled function needs no extra care
- $p(1-p)/n$, so precision grows like $n$ and doubling the length of the run halves the error of every function in it
- $\sqrt{p(1-p)/n}$, so precision grows like $\sqrt n$, and a rare function needs $n \propto 1/p$ for a fixed relative error
- $\sqrt{n\,p(1-p)}$, so the error grows with the run, and short profiles are more precise than long ones of the same code
<!-- YW5zOjI= -->
> $X \sim \mathrm{Bin}(n, p)$, so $\hat p$ is unbiased with variance $p(1-p)/n$; a 95% interval is $\hat p \pm 1.96\,\mathrm{SE}$, and a relative error $\varepsilon$ needs $n \ge 1.96^2(1-p)/(\varepsilon^2 p)$. In the deck's example, 10 s at 1 kHz gives a 5% function $\pm 0.43$ pp, but a 0.5% function $\pm 27.6\%$ relative, so "0.5% to 0.4%" is no evidence. More samples cut variance, not bias (skid, inlining, aliasing, phases): profile Release after warm-up, and settle small differences with a benchmark.
> Ref: Aula/class-14 deck, "Proposition: a sample share is a binomial estimate", "Corollary: how long to profile", "What more samples do not fix: bias", "Worked example 6: answer and interpretation"; rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers)

Q: Time to first output is modelled as $T_{\text{os}} + T_{\text{rt}} + \sum_a T_{\text{load}}(a) + \sum_m \big(T_{\text{type}}(m) + T_{\text{jit}}(m)\big) + T_{\text{app}}$, over the assemblies $a$ and methods $m$ touched before the first output. Which terms do ReadyToRun and Native AOT remove?
- ReadyToRun removes all of $T_{\text{jit}}$ and $T_{\text{load}}$; Native AOT also removes $T_{\text{app}}$, since initialization is precomputed
- ReadyToRun removes most of $T_{\text{jit}}$; Native AOT all of it and most of $T_{\text{load}}$, $T_{\text{type}}$; neither one $T_{\text{app}}$
- ReadyToRun removes $T_{\text{os}}$, as precompiled files map faster; Native AOT removes $T_{\text{jit}}$ only, as loading and types stay the same
- Both remove only $T_{\text{jit}}$, and by the same amount, since they run the same compiler ahead of time; the other terms stay as they were
<!-- YW5zOjE= -->
> ReadyToRun ships precompiled code in the IL assembly, so most methods need no JIT on first call (hot ones are still re-jitted at tier 1). Native AOT statically links app and runtime into one executable with type layouts precomputed: no JIT at all, little loading and type building, a smaller runtime start. Your own initialization (configuration, DI, caches) is untouched by any mode. Observed warm starts: about 260 ms JIT against 60 ms AOT, with a JIT spread of 264 to 439 ms across rounds.
> Ref: Aula/class-14 deck, "Proposition: decomposition of startup time", "Setup 8: ReadyToRun", "Setup 9: Native AOT and trimming", "Worked example 8: startup, observed — and how to read it"; rules/14_aot-profiling-capstone.md, Key concepts (ReadyToRun; Native AOT)

## linking

Q: With dynamic linking and lazy binding, what happens the first time a program calls a shared-library function?
- The loader copies the library's code into the executable, so the call becomes a direct jump
- The call faults into the kernel, which maps the library and then retries the instruction
- The linker resolves the symbol at build time, so the first call costs the same as all others
- The call goes via a PLT stub to the resolver, and later calls jump straight to the target
<!-- YW5zOjM= -->
> Lazy binding defers symbol resolution to the first call: the call goes through a PLT stub and the GOT to the dynamic resolver, which patches the entry so later calls jump directly. Copying library code into the executable at build time is static linking, not something the loader does per call.
> Ref: Aula/class-14 deck, "Setup 4: static linking, dynamic linking, loading", "Dynamic linking: lazy binding through the PLT and GOT"; rules/14_aot-profiling-capstone.md, Key concepts (Linking); CS:APP 3e §7.10, §7.12

Q: Which .NET mechanism is the closest analogue of lazy binding?
- Each method starts as a stub that calls the JIT on first use, then is back-patched
- Each assembly is fully compiled when loaded, so its methods are bound before Main runs
- Each type is resolved by the C# compiler, which writes final addresses into the IL file
- Each call site checks a global method table on every call, so no binding is ever cached
<!-- YW5zOjA= -->
> Assemblies load on first use, and each method begins as a stub that triggers the JIT on its first call and is then back-patched to the compiled code: lazy binding applied to code generation. That is why startup pays assembly loading, type loading and JIT time for every method touched.
> Ref: Aula/class-14 deck, "Setup 6: method entry points and stubs", "The .NET analogue: stubs, back-patching, fix-ups"; rules/14_aot-profiling-capstone.md, Key concepts (The .NET analogue); Richter 4e ch 1 The CLR's Execution Model

Q: What does Dynamic PGO record in tier0 code, and what does tier1 do with it?
- Cache-miss counts per load, used at tier1 to reorder struct fields for better locality
- Allocation sizes per call site, used at tier1 to move hot objects onto the stack instead
- Types at virtual call sites and branch frequencies, used for devirtualization and inlining
- Thread counts per method, used at tier1 to parallelize hot loops across the spare cores
<!-- YW5zOjI= -->
> Hot tier0 code is instrumented to record types seen at virtual and interface call sites, branch frequencies and more; tier1 then uses that profile for guarded devirtualization, inlining and hot/cold layout. Dynamic PGO has been on by default since .NET 8. It does not change data layout or add parallelism.
> Ref: Aula/class-14 deck, "Setup 7: tiers, OSR and Dynamic PGO", "What Dynamic PGO buys: guarded devirtualization"; rules/14_aot-profiling-capstone.md, Key concepts (Tiered compilation and Dynamic PGO); Watson 2e ch 3 JIT Compilation

## aot

Q: A Native AOT build starts much faster than the JIT build, but its hot loop runs slower. What explains this?
- Native AOT code is fixed at publish time, so it lacks the Dynamic PGO that tier1 applies
- Native AOT code runs inside an interpreter, so every loop iteration pays a dispatch overhead
- Native AOT code keeps tier0 quality forever, since it cannot inline across assembly borders
- Native AOT code runs with the GC in a slower mode, since the runtime is statically linked in
<!-- YW5zOjA= -->
> Native AOT compiles the whole program ahead of time, so there is no JIT and no Dynamic PGO at run time: steady-state throughput can be lower than JIT plus PGO, even as startup and working set improve. The code is fully native and optimized, not interpreted or stuck at tier0. For interface-heavy hot code, PGO's guarded devirtualization is exactly what the AOT build cannot do.
> Ref: Aula/class-14 deck, "Deployment modes compared", "Pitfalls (3): AOT and deployment", "Misconceptions"; rules/14_aot-profiling-capstone.md, Key concepts (Native AOT); MS Learn Native AOT deployment

Q: An app serializes objects with reflection-based System.Text.Json and is published with Native AOT and trimming. What does the class recommend?
- Suppress the IL2026 and IL3050 warnings, as the trimmer keeps every type that JSON can reach
- Switch to Reflection.Emit serializers, as they generate their code before the app is trimmed
- Turn trimming off for JSON only, as trimming is the sole cause of the warnings in AOT builds
- Use a source-generated JsonSerializerContext, so the trimmer can see every member it needs
<!-- YW5zOjM= -->
> Under trimming, reflection works only on what the trimmer can see or what is annotated, and reflection-based JSON can silently lose members. Source generators such as JsonSerializerContext make the code visible at build time. Suppressing the warnings hides the bug, and Reflection.Emit is runtime code generation, which Native AOT does not support at all. In the deck's run, `dotnet build` reported IL2026 and IL3050 for both calls, and `dotnet run` already threw because `PublishAot=true` disables reflection-based JSON: the failure shows up in development.
> Ref: Aula/class-14 deck, "Trimming as graph reachability", "Worked example 8: (a) and (b), observed", "Worked example 8: (c) the fix and (d) what was deployed"; rules/14_aot-profiling-capstone.md, Key concepts (Native AOT); MS Learn Native AOT deployment

## profiling

Q: In a sampling profile, what is the difference between a function's inclusive and exclusive time?
- Exclusive time counts its first call only; inclusive time counts every later call too
- Exclusive time is measured on one thread; inclusive time adds the samples of every thread
- Exclusive time counts samples in its own body; inclusive time adds those of its callees
- Exclusive time leaves out JIT time; inclusive time adds the JIT time of that function
<!-- YW5zOjI= -->
> Exclusive time is samples whose instruction pointer is in the function itself; inclusive time also counts samples in everything it calls. A function with high inclusive but low exclusive time is a caller whose cost lives in its callees, so look further down the stack. In a flame graph, width is the inclusive share and the uncovered part of a box is its exclusive share; left-to-right order is alphabetical, not time. In the deck's profile, string.Split had the largest exclusive share (25%) but ParseLine the largest inclusive one (60%).
> Ref: Aula/class-14 deck, "Setup 10: profiler vocabulary", "Reading a flame graph", "Worked example 5: (a) the flame graph, to scale"; rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers); Watson 2e ch 8 ETW Events

Q: A change made a micro-benchmark three times faster, but the end-to-end run improved only about 5%. What is the most likely reason?
- The micro-benchmark ran in Debug, so its timing was inflated and the gain was never real
- The end-to-end run used Native AOT, which cancels gains made by code changes in the JIT
- The end-to-end run hit the roofline, which caps any program's speedup at a few percent
- The optimized code was a small share of total runtime, so Amdahl's law caps the gain
<!-- YW5zOjM= -->
> Amdahl's law: speeding up a part that takes a fraction of the runtime by any factor gives at most the reciprocal of the remaining fraction overall, so a big win on a small part barely moves the total. That is why you profile the whole program first, micro-benchmark the hot spot, then confirm end to end. With $k = 3$ and an overall 1.05, the method was only about 7% of the run. The other explanation is that the micro-benchmark measured conditions the real run lacks (warm caches, no GC pressure, tier-1 code). Native AOT does not cancel code improvements.
> Ref: Aula/class-14 deck, "Motivation 2: the 3× that became 5%", "Theorem: Amdahl's law", "Corollaries you use every day"; rules/14_aot-profiling-capstone.md, Key concepts (Choosing what to fix); CS:APP 3e §1.9.1, §5.14
