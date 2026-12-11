---
quiz: "Class 14 — Whole-program Performance: Linking, Startup, AOT and Profiling: concepts"
tags:
  linking: "Linking, tiered JIT and ReadyToRun"
  aot: "Native AOT and trimming"
  profiling: "Sampling profilers and choosing what to fix"
---

## linking

Q: With dynamic linking and lazy binding, what happens the first time a program calls a shared-library function?
- The loader copies the library's code into the executable, so the call becomes a direct jump
- The call faults into the kernel, which maps the library and then retries the instruction
- The linker resolves the symbol at build time, so the first call costs the same as all others
- The call goes via a PLT stub to the resolver, and later calls jump straight to the target
<!-- YW5zOjM= -->
> Lazy binding defers symbol resolution to the first call: the call goes through a PLT stub and the GOT to the dynamic resolver, which patches the entry so later calls jump directly. Copying library code into the executable at build time is static linking, not something the loader does per call.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Linking); CS:APP 3e ch 7 Linking

Q: Which .NET mechanism is the closest analogue of lazy binding?
- Each method starts as a stub that calls the JIT on first use, then is back-patched
- Each assembly is fully compiled when loaded, so its methods are bound before Main runs
- Each type is resolved by the C# compiler, which writes final addresses into the IL file
- Each call site checks a global method table on every call, so no binding is ever cached
<!-- YW5zOjA= -->
> Assemblies load on first use, and each method begins as a stub that triggers the JIT on its first call and is then back-patched to the compiled code: lazy binding applied to code generation. That is why startup pays assembly loading, type loading and JIT time for every method touched.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (The .NET analogue); Richter 4e ch 1 The CLR's Execution Model

Q: What does Dynamic PGO record in tier0 code, and what does tier1 do with it?
- Cache-miss counts per load, used at tier1 to reorder struct fields for better locality
- Allocation sizes per call site, used at tier1 to move hot objects onto the stack instead
- Types at virtual call sites and branch frequencies, used for devirtualization and inlining
- Thread counts per method, used at tier1 to parallelize hot loops across the spare cores
<!-- YW5zOjI= -->
> Hot tier0 code is instrumented to record types seen at virtual and interface call sites, branch frequencies and more; tier1 then uses that profile for guarded devirtualization, inlining and hot/cold layout. Dynamic PGO has been on by default since .NET 8. It does not change data layout or add parallelism.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Tiered compilation and Dynamic PGO); Watson 2e ch 3 JIT Compilation

Q: An app is published with ReadyToRun. What happens to its startup and to its steady-state throughput?
- Startup is slower, as precompiled code must be verified, but steady state gains from no JIT
- Startup improves with less JIT, and hot methods are still re-jitted at tier1 with PGO
- Startup and steady state both match Native AOT, as the same compiler emits both binaries
- Startup is unchanged, as precompiled code is discarded, but the IL files get much smaller
<!-- YW5zOjE= -->
> ReadyToRun stores precompiled native code in the IL assembly, made version-resilient by indirection cells fixed up at run time. Startup improves because less is jitted, while hot methods are still re-jitted at tier1 with PGO, so steady state stays JIT-quality. The cost is larger files, not smaller ones.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (ReadyToRun); BOTR `readytorun-overview.md`

## aot

Q: A Native AOT build starts much faster than the JIT build, but its hot loop runs slower. What explains this?
- Native AOT code is fixed at publish time, so it lacks the Dynamic PGO that tier1 applies
- Native AOT code runs inside an interpreter, so every loop iteration pays a dispatch overhead
- Native AOT code keeps tier0 quality forever, since it cannot inline across assembly borders
- Native AOT code runs with the GC in a slower mode, since the runtime is statically linked in
<!-- YW5zOjA= -->
> Native AOT compiles the whole program ahead of time, so there is no JIT and no Dynamic PGO at run time: steady-state throughput can be lower than JIT plus PGO, even as startup and working set improve. The code is fully native and optimized, not interpreted or stuck at tier0.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Native AOT) and Common pitfalls; MS Learn *Native AOT deployment*

Q: An app serializes objects with reflection-based System.Text.Json and is published with Native AOT and trimming. What does the class recommend?
- Suppress the IL2026 and IL3050 warnings, as the trimmer keeps every type that JSON can reach
- Switch to Reflection.Emit serializers, as they generate their code before the app is trimmed
- Turn trimming off for JSON only, as trimming is the sole cause of the warnings in AOT builds
- Use a source-generated JsonSerializerContext, so the trimmer can see every member it needs
<!-- YW5zOjM= -->
> Under trimming, reflection works only on what the trimmer can see or what is annotated, and reflection-based JSON can silently lose members. Source generators such as JsonSerializerContext make the code visible at build time. Suppressing the warnings hides the bug, and Reflection.Emit is runtime code generation, which Native AOT does not support at all.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Native AOT) and Common pitfalls; MS Learn *Native AOT deployment*

## profiling

Q: How should you read the horizontal axis of a flame graph?
- As time: frames further right ran later during the recorded part of the program
- As sample share: a frame's width is its fraction of samples, names sorted alphabetically
- As memory: a frame's width is the number of bytes that function allocated while sampled
- As call count: a frame's width is how many times the function was entered by its caller
<!-- YW5zOjE= -->
> Width is the share of samples, vertical position is stack depth, and horizontal order is alphabetical, not chronological. Reading the x-axis as time is the classic flame-graph mistake. Samples measure where time was spent, not how often a function was called or what it allocated.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers) and Common pitfalls; Watson 2e ch 8 ETW Events

Q: In a sampling profile, what is the difference between a function's inclusive and exclusive time?
- Exclusive time counts its first call only; inclusive time counts every later call too
- Exclusive time is measured on one thread; inclusive time adds the samples of every thread
- Exclusive time counts samples in its own body; inclusive time adds those of its callees
- Exclusive time leaves out JIT time; inclusive time adds the JIT time of that function
<!-- YW5zOjI= -->
> Exclusive time is samples whose instruction pointer is in the function itself; inclusive time also counts samples in everything it calls. A function with high inclusive but low exclusive time is a caller whose cost lives in its callees, so look further down the stack.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers); Watson 2e ch 8 ETW Events

Q: A change made a micro-benchmark three times faster, but the end-to-end run improved only about 5%. What is the most likely reason?
- The micro-benchmark ran in Debug, so its timing was inflated and the gain was never real
- The end-to-end run used Native AOT, which cancels gains made by code changes in the JIT
- The end-to-end run hit the roofline, which caps any program's speedup at a few percent
- The optimized code was a small share of total runtime, so Amdahl's law caps the gain
<!-- YW5zOjM= -->
> Amdahl's law: speeding up a part that takes a fraction of the runtime by any factor gives at most the reciprocal of the remaining fraction overall, so a big win on a small part barely moves the total. That is why you profile the whole program first, micro-benchmark the hot spot, then confirm end to end. Native AOT does not cancel code improvements.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Choosing what to fix) and Common pitfalls; CS:APP 3e 5.14 Identifying and Eliminating Performance Bottlenecks

Q: Why must a CPU profile come from a Release build that has run long enough?
- Short runs fill the sample buffer too fast, so the profiler drops the frames from hot loops
- Short or Debug runs are dominated by tier0 code and JIT time, not the code you will ship
- Release builds expose hardware counters, which sampling profilers need to take any samples
- Release builds turn on symbol resolution, which Debug builds strip for faster compilation
<!-- YW5zOjE= -->
> Early in a run, methods execute as tier0 code and the JIT itself takes many samples; a Debug build is not the optimized code you ship. Run in Release long enough for tier1 code to dominate the samples. Symbol problems are a separate issue, such as missing perf maps for JIT frames.
> Ref: rules/14_aot-profiling-capstone.md, Common pitfalls and Key concepts (Tiered compilation and Dynamic PGO); Watson 2e ch 3 JIT Compilation
