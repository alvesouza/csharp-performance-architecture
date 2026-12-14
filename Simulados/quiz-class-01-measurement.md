---
quiz: "Class 01 — Measurement and the Performance Model: concepts"
tags:
  foundations: "Foundations: Amdahl's fractions, Error, same-run ratios"
  perf-model: "Performance model: CPE, crossover, cycles vs. time"
  jit-noise: "Tiers, OSR and what the JIT removes"
  bdn: "BenchmarkDotNet and reading its statistics"
---

## foundations

Q: A profiler run on the *optimised* program shows that a fraction $\beta$ of the new run time is spent in a mode that the change sped up by a factor $k$; the rest is unchanged. Which overall speedup $S = T_{\text{old}}/T_{\text{new}}$ and original fraction $\alpha$ (share of the old time) follow?
- $S = 1/[(1-\beta)+\beta/k]$ and $\alpha = \beta$, since a fraction read from any profile can go straight into Amdahl's formula
- $S = (1-\beta)+k\beta$ and $\alpha = k\beta/[(1-\beta)+k\beta]$, since the enhanced part took $k\beta$ before the change
- $S = 1/(1-\beta)$ and $\alpha = \beta/k$, since the enhanced part is the floor of the new run time once it is sped up
- $S = k\beta$ and $\alpha = \beta/[(1-\beta)+\beta/k]$, since only the enhanced part contributes to the old run time
<!-- YW5zOjE= -->
> Set $T_{\text{new}}=1$: the unenhanced part took $1-\beta$ before and after, the enhanced part took $k\beta$ before. So $T_{\text{old}}=(1-\beta)+k\beta$, which is $S$, and $\alpha = k\beta/T_{\text{old}}$. Amdahl's $\alpha$ is a share of the *old* time; plugging the new-time share $\beta$ into $1/[(1-\alpha)+\alpha/k]$ understates the gain. With $\beta=0.5$, $k=10$: $S=5.5$ and $\alpha\approx 0.91$, not "half the time, so at most $2\times$".
> Ref: Aula/class-01 deck, "Inverting Amdahl: fractions measured after the change", "Worked example 4: solution"; rules/01_measurement.md, Key concepts (Amdahl's law); H&P 6e Exercise 1.13

Q: BenchmarkDotNet reports Error $= t_{0.9995,\,n-1}\, s/\sqrt{n}$ for $n$ iteration samples with standard deviation $s$. You quadruple the number of iterations on the same, equally noisy machine. What happens to StdDev and Error?
- Both fall by about half, because more samples average away the noise of each single iteration as well as that of the mean
- StdDev falls by about half and Error stays put, because Error is fixed by the 99.9% confidence level rather than by $n$
- Both stay about the same, because the 99.9% interval already accounts for every sample that the longer run will add
- StdDev stays about the same and Error falls by about half, because only the uncertainty of the mean shrinks as $1/\sqrt{n}$
<!-- YW5zOjM= -->
> StdDev estimates the noise of one iteration, a property of the machine and the code; more samples estimate it better but do not shrink it. Error is the half-width of the 99.9% confidence interval of the mean, $t\,s/\sqrt{n}$: with $4n$ samples it is about half as large (a little less, since the $t$ quantile also falls). The deck's misconception table: more iterations make *Error* smaller, not StdDev.
> Ref: Aula/class-01 deck, "Proposition 4 (what BenchmarkDotNet's Error is)", "Misconceptions"; rules/01_measurement.md, Key concepts (Statistics to read); Akinshin, Pro .NET Benchmarking, ch 4 (Statistics for Performance Engineers)

Q: Model each timing as true cost × run-level factor $c$ (clock, thermal state, background load) × independent noise: $A = a\,c\,\varepsilon_A$ and $B = b\,c\,\varepsilon_B$. Why does a Ratio measured within one run estimate $a/b$ better than two Means taken from runs on different days?
- Within one run both share the same $c$, which cancels in $A/B$; across runs the drift $\ln(c_1/c_2)$ is added to the error
- Within one run the noise terms $\varepsilon_A$ and $\varepsilon_B$ cancel exactly, so the ratio carries no sampling error at all
- Across runs $c$ cancels as well, but the ratio is built from medians, which are less noisy than the means of the two runs
- Within one run BenchmarkDotNet counts cycles instead of time, so $c$ never enters the measurement of either method
<!-- YW5zOjA= -->
> Taking logs, $\ln(A/B)=\ln(a/b)+\ln\varepsilon_A-\ln\varepsilon_B$ in one run: the shared factor $c$ cancels. Across runs the term $\ln(c_1/c_2)$ stays in. The independent noise does not cancel, which is why the ratio comes with RatioSD; and the ratio is still a ratio of times, not cycles. Hence the rule: re-run the baseline every time.
> Ref: Aula/class-01 deck, "Proposition 5 (why a same-run ratio is more stable)"; rules/01_measurement.md, Key concepts (BenchmarkDotNet model); Akinshin, Pro .NET Benchmarking, ch 3 (How Environment Affects Performance)

## perf-model

Q: Two versions of a routine cost $T_1(n) = a_1 + c_1 n$ and $T_2(n) = a_2 + c_2 n$ cycles, where $c_1 > c_2$ (version 2 has the lower CPE) and $a_2 > a_1$ (version 2 has more set-up). For which $n$ is version 2 faster?
- For $n > (a_2 - a_1)/(c_1 + c_2)$, the set-up gap shared out over the two per-element costs
- For $n < (a_2 - a_1)/(c_1 - c_2)$, since the version with more set-up wins while inputs stay small
- For $n > (a_2 - a_1)/(c_1 - c_2)$, once the per-element saving has paid back the extra set-up
- For every $n \ge 1$, since the lower CPE dominates the linear cost model from the first element on
<!-- YW5zOjI= -->
> $T_2 < T_1 \iff (c_1-c_2)\,n > a_2-a_1$; dividing by $c_1-c_2>0$ keeps the direction, so $n > n^* = (a_2-a_1)/(c_1-c_2)$. Low-overhead, high-CPE code wins small inputs; low-CPE code (SIMD prologues, allocation, a dictionary build) needs $n$ large enough to amortise its set-up. In CS:APP's three variants $60+35n$, $136+4n$, $157+1.25n$ each one wins a different range, which is why a benchmark sweeps $n$ with `[Params]`.
> Ref: Aula/class-01 deck, "Proposition 3 (linear cost model and crossover)", "Worked example 2: steps and answer"; rules/01_measurement.md, Key concepts (Cycles per element); CS:APP 3e §5.2

Q: You compare two loop versions measured on different days on the same laptop, an i7-9750H whose name string says "@ 2.60GHz". Why is CPE a more robust unit for that comparison than ns/element?
- It includes the fixed set-up overhead, so it captures call costs that the ns/element figure leaves out
- It is read from the operating system timer, which has a finer resolution than the `Stopwatch` class
- It grows with the number of elements, so it exposes the algorithm's big-O class directly in the data
- It is counted in cycles, so it does not move when turbo or power states change the clock frequency
<!-- YW5zOjM= -->
> ns/element $=$ CPE $/ f$, and $f$ is not constant: 2.60 GHz is the base clock, the chip runs above it under load and falls back when hot or on battery. Converting ns to CPE with the base clock is itself a pitfall; count cycles (`TotalCycles`) or pin the clock. CPE is the slope, so it excludes the fixed overhead and does not depend on $n$.
> Ref: Aula/class-01 deck, "From cycles to time, and why $f$ moves", "Pitfalls: reading the result"; rules/01_measurement.md, Key concepts (Cycles per element); CS:APP 3e §5.2

## jit-noise

Q: A method is called once and spends seconds in one long loop `for (i = 0; i < a.Length; i++) s += a[i];`. On .NET 10 with default settings, what does the real disassembly show about the code that runs most of that loop?
- An OSR version entered mid-loop from the Tier-0 frame, which keeps the bounds check because it cannot prove its inherited `i` began at 0
- The Tier-1 Dynamic PGO version, reached after the call-count threshold, with the bounds check gone because `i` runs from 0 to `a.Length`
- The Tier-0 version for the whole loop, because a method that is called only once never reaches the threshold for being recompiled
- A ReadyToRun version loaded from the assembly, because methods that contain loops bypass the tiered pipeline and are precompiled
<!-- YW5zOjA= -->
> A method called once never reaches the call-count threshold, but the Tier-0 code has an OSR patchpoint (a back-edge counter starting at 1000): when it fires, execution jumps into a Tier1-OSR version mid-loop. Its prologue reads `a`, `s` and `i` from the Tier-0 frame, the loop runs in registers (6 instructions per element), and the bounds check stays. Only the full Tier-1 version (24 bytes, 4 instructions per element) removes it.
> Ref: Aula/class-01 deck, "Real Tier-0 code: the OSR patchpoint", "Real Tier1-OSR code: optimised, mid-loop entry", "Real Tier-1 code (Dynamic PGO): the steady state"; rules/01_measurement.md, Key concepts (Tiered compilation and warm-up)

Q: `static void Discard(int[] a)` sums the array into a local `s` and never uses `s`. What did the real Tier-1 listing of this method show on .NET 10?
- The whole method body was removed, leaving one `ret`, so a timer around it measures only the call overhead
- The loop and the loads were kept unchanged, because RyuJIT never removes work that reads from an array
- The `add eax, [rcx]` was gone but an empty counting loop remained, so it times a loop that touches no memory
- The sum was folded into a constant at compile time, because the array contents were known when it was jitted
<!-- YW5zOjI= -->
> The loads and adds vanished; the counting loop itself stayed. A `Stopwatch` around `Discard` therefore times a loop with no cache misses and no data dependence: a different program. What survives depends on the compiler, its version and the code shape (a constant loop of 1000 additions was *not* folded), so read the disassembly. The fix is to return the result; BenchmarkDotNet consumes return values.
> Ref: Aula/class-01 deck, "Dead code: a discarded result, real Tier-1 output", "A constant loop that was not folded"; rules/01_measurement.md, Key concepts (Why a Stopwatch loop lies); Akinshin, Pro .NET Benchmarking, ch 2 (Common Benchmarking Pitfalls)

Q: A benchmark sums `a[i]` for `i < Size`, where `Size` is a `static readonly int` set to 1000. Why can its Tier-1 code be faster than the production code it is meant to represent?
- `static readonly` fields stay in registers for the whole process, so reading `Size` costs nothing at any tier
- At Tier 1 the class is initialised, so `Size` is baked in as a constant and the JIT can clone a check-free loop
- The C# compiler replaces `static readonly` with a literal, so the JIT sees the same constant as for a `const`
- Tier-1 code drops bounds checks on any loop whose limit is a field, while production code without one keeps them
<!-- YW5zOjE= -->
> When Tier 1 compiles the method the class is already initialised, so the JIT reads `Size` once and emits `0x3E8` = 1000. It then cloned the loop: if `a.Length` $\ge 1000$ a copy without bounds checks runs. Production code whose bound is a run-time value gets neither. Roslyn does not turn `static readonly` into a literal; the JIT does it at run time. Use `[Params]` or an instance field set in `[GlobalSetup]`.
> Ref: Aula/class-01 deck, "static readonly becomes a constant at Tier 1", "Pitfalls: writing the benchmark"; rules/01_measurement.md, Common pitfalls

## bdn

Q: A colleague puts `[IterationSetup]` on a microbenchmark that runs about 20 ns per call, to refill its input array before each iteration. What does that cost?
- Nothing, because BenchmarkDotNet subtracts the setup time from every measured invocation
- The benchmark looks faster, since freshly written data keeps every element in the L1 cache
- Invocation batching is switched off, so timer overhead swamps the tiny per-call measurement
- The JIT recompiles the method at Tier0 before every iteration, so it never reaches Tier1
<!-- YW5zOjI= -->
> `[IterationSetup]` disables BenchmarkDotNet's invocation batching, so each iteration is a single short invocation and the timer's own overhead dominates. The course reserves it for operations of about 100 ms or more; for anything shorter, prepare data in `[GlobalSetup]`.
> Ref: Aula/class-01 deck, "Pitfalls: setting up the measurement", "Benchmark vocabulary (BenchmarkDotNet)"; rules/01_measurement.md, Common pitfalls

Q: A benchmark's iterations fall into two separate clusters of times instead of one spread. What response does the course recommend?
- Report the mean of both clusters, since averaging many iterations cancels the difference out
- Treat it as a sign of two code versions or memory placements and investigate before reporting
- Drop the slower cluster as outliers, since only the fastest iterations reflect the true cost
- Report the Mean instead of the Median, since the mean is the statistic that resists a long tail
<!-- YW5zOjE= -->
> Timing noise is one-sided and makes a long right tail, which the median resists; two separated humps are something else: two code versions (tiers) or two memory placements. Averaging hides the effect instead of measuring it. The last option inverts the rule: the median, not the mean, resists the tail that GC pauses and interrupts create.
> Ref: Aula/class-01 deck, "Mean vs. median when the noise has a tail", "Enough statistics to not fool yourself"; rules/01_measurement.md, Key concepts (Statistics to read); Akinshin, Pro .NET Benchmarking, ch 4 (Statistics for Performance Engineers)
