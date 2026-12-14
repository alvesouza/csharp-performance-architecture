---
quiz: "Class 14 — Whole-program Performance: Linking, Startup, AOT and Profiling: foundations"
tags:
  foundations: "Foundations: the capstone method and the JIT/AOT trade-off"
  formal-setup: "The models: trimming as linking, and sampling"
  conditions: "When a flame graph or an AOT build can be trusted"
  assumptions: "Assumptions behind micro-tuning and startup numbers"
  formal-results: "Stating Amdahl's bound and the relocation rule"
  empirics: "Measuring it: the tool chain and named JIT frames"
---

## foundations

Q: The capstone asks you to make a realistic tool faster and report the result. Which method does the course require for each change?
- Profile the whole program, write a hypothesis and prediction, change one thing, re-measure end to end, keep or revert it
- Apply every technique of the course at once, then profile the result, since combined changes reveal their interactions
- Micro-benchmark each method in isolation and keep any change that speeds it up, since local gains always add up
- Report the best single run after all changes, since the fastest run is the one least disturbed by background noise
<!-- YW5zOjA= -->
> One hypothesis per change, a written prediction, the measurement and the verdict: only then can a gain (or a loss) be credited to a change. The whole-program profile says where time goes; local gains do not add up when the part was never hot. The baseline stays runnable, and results are ratios with dispersion, never a best run. The grade is the method: a measured, explained 2x beats an unexplained 5x.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Capstone discipline; Choosing what to fix); Aula/class-14 deck, "Capstone walk-through: a JSON log aggregator", "Pitfalls (1): method"; CS:APP 3e §5.14

Q: A team must choose between the default JIT and Native AOT for a program. Which reasoning matches the course's model of the two?
- Native AOT is faster in every respect, since code compiled ahead of time is always better optimized than code a JIT emits
- The JIT is faster in every respect, since tier1 code with Dynamic PGO beats static code at startup and in steady state alike
- The two differ only in binary size, since both run the same RyuJIT optimizations, so the choice concerns deployment alone
- JIT starts slower but reaches an adaptive peak; AOT starts at once with a static peak; the lifetime decides, so measure both
<!-- YW5zOjM= -->
> The JIT pays assembly loading, type loading and compilation at startup, then recompiles hot code with Dynamic PGO, so a long-running service can beat static code. Native AOT does all of that at publish time: no JIT and a small working set, but no runtime PGO. Which wins depends on how long the process lives and what it does, so "AOT for CLI tools, JIT for services" is a hypothesis for the lab to test.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Tiered compilation and Dynamic PGO; Native AOT); Aula/class-14 deck, "Deployment modes compared", "Proposition: the AOT/JIT break-even"

## formal-setup

Q: Native AOT trims the program before compiling it, much as a static linker drops unreferenced sections. What does trimming remove, and why does reflection interfere with it?
- It removes all code in which the profiler saw no samples, so methods reached only by reflection are kept as a precaution
- It removes debug symbols and metadata only, so reflection keeps working, though stack traces lose their method names
- It drops code that static analysis finds unreachable; reflection hides reachability from it, hence warnings and annotations
- It removes every generic instantiation over value types, so reflection fails whenever it touches a generic type
<!-- YW5zOjI= -->
> Trimming is dead-code elimination for the whole program plus runtime: whatever the compiler cannot reach from the entry point is dropped. A member used only through reflection is invisible to that analysis, so it may vanish; the analyzers flag such code (IL2026, IL3050) and `[DynamicallyAccessedMembers]` or source generators make reachability visible. It is a static analysis, not a profile.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Linking; Native AOT); Aula/class-14 deck, "Trimming as graph reachability", "What breaks under AOT, and the replacement"; CS:APP 3e ch 7

Q: A sampling profiler interrupts the program every period and records the instruction pointer and the call stack. Which statement of what the samples measure is correct?
- Samples count every call exactly, giving each function's call count and exact time with no statistical error at all
- A function's share of samples estimates its share of CPU time; the error shrinks as more samples are taken
- Samples measure the wall-clock time of every thread, including threads blocked on I/O or locks, in the CPU view
- Sampling overhead grows with the number of calls the program makes, so it is best kept for programs with few calls
<!-- YW5zOjE= -->
> Samples land in proportion to where the CPU spends time, so the profile is a statistical estimate: more samples, smaller error, and beware skid and inlined frames. Overhead depends on the sampling rate, not on how many calls happen, unlike instrumentation. A CPU-sampling view sees only threads that are running; waiting needs a thread-time view.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers); Aula/class-14 deck, "Setup 10: profiler vocabulary", "How a sampling profiler works", "Proposition: a sample share is a binomial estimate"; Watson 2e ch 8

## conditions

Q: A service shows low CPU and high request latency, and a CPU-sampling flame graph shows nothing wide. Under which condition would a CPU flame graph have shown where the latency goes?
- Only if the build had been a Debug build, since Release inlining hides the frames responsible for the waiting
- Only if the sampling rate were raised high enough, since short waits fall between samples at the default period
- Only if that time were spent running on a CPU; waiting on I/O or locks needs a thread-time or wall-clock view
- Only if the program were published with Native AOT, since JIT frames cannot appear in a CPU-sampling flame graph
<!-- YW5zOjI= -->
> CPU sampling records only threads that are on a CPU, so time a request spends blocked on I/O, locks or the thread-pool queue leaves no samples. Low CPU with high latency is exactly that case: open a thread-time / wall-clock view (or `dotnet-counters` for the thread pool) instead. Debug builds distort the profile, and the sampling rate does not make waits visible.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers); Aula/class-14 deck, "CPU view vs thread-time view", "Pitfalls (2): profiling"

Q: A program builds and runs as a Native AOT binary on the first try. Under which condition can you trust it to behave like its JIT build?
- When the trim and AOT analyzer warnings (IL2026, IL3050) are at zero and nothing needs runtime code generation
- When it starts faster than the JIT build (less JIT work), since that shows trimming removed only unused code
- When it passes one smoke test on the build machine, since an AOT binary holds no code that depends on the host
- When the warnings are suppressed with `#pragma`, since they are advisory and the compiler has already chosen the code
<!-- YW5zOjA= -->
> Each trim/AOT warning marks code that may fail at run time: a member trimmed away under reflection, or a call that needs code generation (`Reflection.Emit`, dynamic assembly loading) that AOT cannot provide. Reflection-based JSON can silently lose members. Only zero warnings, with source generators where reflection was used, gives that assurance; a fast start or one passing run does not, and suppression hides the failure.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Native AOT), Common pitfalls; Aula/class-14 deck, "Trimming as graph reachability", "Worked example 8: (a) and (b), observed"

## assumptions

Q: Each hot method was tuned in a micro-benchmark, where its code alone occupies the core's front end. In the whole program the gains vanish and front-end stalls appear. Which dropped assumption explains it?
- That the data fits in L1; the whole program's data evicts the micro-benchmark's arrays, so the stalls are back-end misses
- That the hot code fits the I-cache, µop cache and iTLB; inlining, unrolling and many instantiations together overflow them
- That tiering is off; in the whole program every method runs at tier0, which is what produces the front-end stalls
- That the GC is idle; collections in the whole program flush the instruction cache, which shows as front-end stalls
<!-- YW5zOjE= -->
> In isolation a method's code fits comfortably in the instruction-side caches. In the program, aggressive inlining and unrolling and one native copy per value-type generic instantiation add up, and once the hot code exceeds the I-cache, µop cache or iTLB the front end stalls even though each method looks fast alone (Top-Down: front-end bound). Data misses are back-end stalls, a different category.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Code size and the front end); Aula/class-14 deck, "Code size, trimming and the instruction cache"; Bakhvalov, Performance Analysis and Tuning on Modern CPUs 2e

Q: A team measures the startup of their tool once and reports that number. Which assumption does that rest on, and what does the course require instead?
- That startup is the time until the process exits; the course requires timing it from inside `Main` with a `Stopwatch` alone
- That startup scales with binary size; the course requires reporting the size of the executable as the startup measure
- That the JIT dominates startup; the course requires measuring with `DOTNET_TieredCompilation=0` to remove tiering noise
- That every launch costs the same; cold and warm starts differ, so many runs, median and spread, with the cache state named
<!-- YW5zOjM= -->
> After a reboot or file-cache flush the binary comes from disk; afterwards it comes from the page cache, so one run is either cold or warm and says nothing about the other. The course defines the end point as time to first useful output (not process exit), runs an external launcher many times, reports median and spread, and names the cache state, alongside peak working set and binary size.
> Ref: rules/14_aot-profiling-capstone.md, Common pitfalls; Aula/class-14 deck, "Measuring startup honestly", "Startup measurement code"

## formal-results

Q: A part takes a fraction $\alpha \in (0,1)$ of a program's original time and is sped up by a factor $k > 1$, the rest unchanged. Which statement of the overall speed-up $S$ is correct and complete?
- $S = k\alpha + (1-\alpha)$, which grows linearly in $k$, so a large enough local speed-up always pays off end to end
- $S = 1/(\alpha + (1-\alpha)/k)$, which tends to $1/\alpha$, so the part sped up sets the ceiling for the whole program
- $S = 1/((1-\alpha) + \alpha/k)$, which equals $k$ whenever $\alpha > 1/2$, since the part then dominates the run time
- $S = 1/((1-\alpha) + \alpha/k)$, strictly below $1/(1-\alpha)$ for every finite $k$, so 10x on 10% gives about 1.1x
<!-- YW5zOjM= -->
> The new time is $(1-\alpha) + \alpha/k$ of the old, so $S = 1/((1-\alpha)+\alpha/k)$, rising with $k$ toward the ceiling $1/(1-\alpha)$ set by the untouched part. That is why the whole-program profile comes first: it gives $\alpha$, and with it the most any fix can win. The other forms misplace $\alpha$ or $k$, or confuse the local factor with the overall one.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Choosing what to fix); Aula/class-14 deck, "Theorem: Amdahl's law", "Corollaries you use every day"; CS:APP 3e §1.9.1, §5.14

Q: A reference of type `R_X86_64_PC32` sits at offset $o$ in a section placed at address $A_s$; the referenced symbol is at $A_{\text{sym}}$ and the entry's addend is $a$ ($-4$ for the 4-byte field that ends a `call`). Which value does the linker store, and why is it right?
- $A_{\text{sym}} + a$, since the CPU jumps to the stored absolute address, so where the reference itself sits plays no part
- $A_{\text{sym}} + a - (A_s + o)$, since the CPU adds the stored value to the next instruction's address, $A_s + o + 4$
- $A_{\text{sym}} - (A_s + o) - a$, since the addend is subtracted because the CPU adds the next instruction's address twice
- $(A_s + o) - A_{\text{sym}} + a$, since the stored value is a backward distance, as calls always jump to lower addresses
<!-- YW5zOjE= -->
> The reference address is $A_s + o$. At run time the target is PC + stored value, where PC is the address of the next instruction, $A_s + o + 4$ because the field ends the instruction; so stored $= A_{\text{sym}} - 4 - (A_s + o)$, which is the formula with $a = -4$. In CS:APP Problem 7.5 (`.text` at `0x4004d0`, offset `0xa`, `swap` at `0x4004e8`) it gives `0xa`. The absolute form $A_{\text{sym}} + a$ is the `R_X86_64_32` case. ReadyToRun's indirection cells apply the same "patch a slot, then jump through it" idea at run time.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Linking); Aula/class-14 deck, "Setup 3: relocation", "The relocation algorithm", "Worked example 4: steps, answer, check"; CS:APP 3e §7.7

## empirics

Q: A capstone program is slow and you start investigating. In which order does the course use its tools, and what does each one answer?
- `dotnet-counters` first for live triage, then `dotnet-trace` CPU samples for where, then `perf` PMU counters for why
- `perf stat` first for the PMU counters, then BenchmarkDotNet on the whole program, then `dotnet-counters` as proof
- BenchmarkDotNet first on every method, then `dotnet-trace` to confirm the slowest one, then PerfView to report it
- PerfView first in Debug builds for clear stacks, then `dotnet-counters` to time each method, then `perf` for the GC
<!-- YW5zOjA= -->
> Counters show live CPU, GC, allocation rate, thread pool and exceptions, which tells you what kind of problem it is. A CPU sample trace (flame graph) shows where the time goes; PMU counters (IPC, misses per 1000 instructions) say why a hot function is slow. BenchmarkDotNet comes after, to measure a variant of the hot spot, and profiles come from Release builds.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers); Aula/class-14 deck, "Empirical side: the tool chain, in the order you use it", "PMU counters: from where to why"

Q: `perf record -g` on a .NET app under Linux attributes most samples to unnamed addresses in anonymous memory. What is missing, and why?
- Debug symbols for the native runtime, since `perf` reads managed method names from the PDB files shipped with the app
- Root privileges, since `perf` only names frames for processes it may attach to, and otherwise shows raw addresses
- `DOTNET_PerfMapEnabled=1`, since JIT code has no symbol file and the runtime must write a map for `perf` to name it
- A Native AOT build, since `perf` can only sample statically linked executables and skips JIT-compiled code entirely
<!-- YW5zOjI= -->
> JIT-compiled methods live in memory the runtime allocated at run time, with no symbol file behind them. With `DOTNET_PerfMapEnabled=1` the runtime writes a perf map of address ranges to method names, which `perf` uses to label the frames. `perf` does sample JIT code (the samples are there, just unnamed), and PDBs are not what it reads.
> Ref: rules/14_aot-profiling-capstone.md, Key concepts (Sampling profilers), Common pitfalls; Aula/class-14 deck, "How a sampling profiler works", "PerfView (Windows) and perf (Linux)"
