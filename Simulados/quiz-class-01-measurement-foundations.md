---
quiz: "Class 01 — Measurement and the Performance Model: foundations"
tags:
  foundations: "Foundations: how a performance claim is built"
  formal-setup: "The cost model: iron law, CPE, Amdahl"
  conditions: "When a speed-up bound or a measured difference holds"
  assumptions: "Assumptions behind the model and what each buys"
  formal-results: "Stating the laws and the reported statistics"
  empirics: "Measuring it: BenchmarkDotNet, sweeps, jobs"
---

## foundations

Q: The iron law writes CPU time as $T = N_{\text{instr}} \times \text{CPI} \times t_{\text{cycle}}$, where $N_{\text{instr}}$ is the dynamic instruction count, CPI the average cycles per instruction and $t_{\text{cycle}} = 1/f$ the clock period. Which reading of what moves each factor is correct?
- $N_{\text{instr}}$ is set by the clock and power plan, CPI by the algorithm, and $t_{\text{cycle}}$ by the cache hierarchy
- $N_{\text{instr}}$ is set by algorithm and compiler, CPI by the microarchitecture, and $t_{\text{cycle}}$ by the clock rate
- $N_{\text{instr}}$ is set by the microarchitecture, CPI by the compiler alone, and $t_{\text{cycle}}$ by the instruction mix
- $N_{\text{instr}}$ is fixed by the big-$O$ class, so only CPI and $t_{\text{cycle}}$ can change between two versions
<!-- YW5zOjE= -->
> The iron law splits time into three factors with three different owners: the algorithm and the JIT decide how many instructions run, the core (pipelining, caches, prediction) decides how many cycles each one costs on average, and the clock sets the cycle length. Big-$O$ does not fix $N_{\text{instr}}$: two programs in the same class can differ by a large constant factor, which is the whole point of the course.
> Ref: rules/01_measurement.md, Key concepts; Aula/class-01 deck, "Proposition 1 (processor performance equation)", "Who controls which factor, in C#"; H&P 6e ch 1

Q: The course accepts a performance claim only in one form. A student reports "my parser takes 12 ms". What must be added before it counts as a claim under the course's rules?
- A ratio against a baseline method measured in the same run, with the CPU, the runtime and the dispersion named
- The absolute time converted to nanoseconds per element, so that it can be compared with numbers from other machines
- A second absolute time measured on a faster desktop machine, so the reader can see how the code scales with hardware
- The big-$O$ complexity of the parser, since a constant-factor time is meaningless without the asymptotic class
<!-- YW5zOjA= -->
> The claim is a ratio to a baseline in the same run: both sides then share the same machine state, clock behaviour and runtime, so most of the noise cancels. The CPU and runtime are named because cache sizes, pipeline width and the JIT change the answer; dispersion is needed to tell a real difference from noise. An absolute time from one machine, or a time from another machine, is not evidence.
> Ref: rules/01_measurement.md, Learning goals; Aula/class-01 deck, "Motivation: performance is a measured quantity"

## formal-setup

Q: A loop over $n$ elements is modelled as $T(n) \approx K + \text{CPE}\cdot n$, where $K$ is the fixed call/setup/exit overhead. A student measures one size $n_0$ and reports $T(n_0)/n_0$ as the CPE. What is wrong with that estimate?
- It understates the CPE by $K/n_0$, because the fixed overhead is divided out of the total before reporting it
- It is exact for any $n_0$, because the model is linear and so one point fixes the slope of the line through the origin
- It overstates the CPE by $K/n_0$, a bias that vanishes only for large $n_0$; the CPE is the slope of a fit over several $n$
- It measures $K$ rather than the CPE, because at a single size the overhead dominates whatever the value of $n_0$ is
<!-- YW5zOjI= -->
> By the model, $T(n_0)/n_0 = \text{CPE} + K/n_0$: the per-element average includes the overhead spread over the elements, so it is too high, badly so for small $n_0$. The CPE is defined as the slope of $T(n)$, which you estimate from several sizes. The line does not pass through the origin unless $K=0$, which is why one point is not enough.
> Ref: Aula/class-01 deck, "Definition: cycles per element (CPE)"; rules/01_measurement.md, Key concepts (Cycles per element); CS:APP 3e §5.2

Q: Amdahl's law is stated for a fraction $\alpha$ of the run time that is sped up by a factor $k$. What exactly is $\alpha$ a fraction of?
- Of the source lines in the program, since the optimised lines are the ones whose share of the work is reduced
- Of the run time measured after the optimisation, since that is the program the user finally runs and observes
- Of the dynamic instruction count, since the iron law makes time proportional to the number of instructions
- Of the run time of the original program, measured by profiling before any part of it has been optimised
<!-- YW5zOjM= -->
> $\alpha$ is a share of the original wall-clock time, which is why the course says "profile first": you need $\alpha$ before you can bound the gain. A share of lines says nothing about time, and a share of instructions ignores CPI differences between the parts. A share of the time after optimisation is a different number (it shrinks as $k$ grows) and plugged into the formula it gives the wrong speed-up.
> Ref: Aula/class-01 deck, "Set-up for Amdahl: fractions and factors"; rules/01_measurement.md, Key concepts (Amdahl's law); CS:APP 3e §1.9.1

## conditions

Q: Amdahl's ceiling $S_\infty = 1/(1-\alpha)$, with $\alpha$ the original time share of the part sped up, is sometimes beaten in practice. Which violated condition of the model explains a measured overall speed-up above $1/(1-\alpha)$?
- The optimised part ran fewer instructions than before, which the law does not allow for when it computes the gain
- The measurement used the median instead of the mean, and the median always reports a larger overall speed-up
- The change also sped up the untouched part, e.g. by shrinking the cache footprint it shared with the optimised code
- The factor $k$ for the optimised part was larger than the number of cores, which the law caps without saying so
<!-- YW5zOjI= -->
> The law assumes the remaining fraction $1-\alpha$ costs exactly what it did before. If the optimisation also helps the rest (less cache pressure, fewer GCs, better branch history), that premise fails and the bound no longer applies. Fewer instructions is simply how $k>1$ is achieved, and the law has no core count in it.
> Ref: rules/01_measurement.md, Key concepts (Amdahl's law); Aula/class-01 deck, "Set-up for Amdahl: fractions and factors", "Proposition 2 (Amdahl's law)"; CS:APP 3e §1.9.1

Q: Two methods run in one BenchmarkDotNet run. Their means differ by 4%, the StdDev of each is about 5% of its mean, and the two Mean ± Error intervals overlap. Under the course's rules, what may you conclude?
- Method B is 4% faster, because a difference measured within one run is always a valid ratio against the baseline
- No difference is established; reduce noise or add iterations until the intervals separate and the CV is under 3%
- Method A is faster, because when the intervals overlap the method with the smaller StdDev is taken to be the winner
- The two methods are equally fast, since overlapping intervals prove that the true means are identical to each other
<!-- YW5zOjE= -->
> A difference counts only when it is clearly outside the noise: the confidence intervals must be apart, and the lab target is a run-to-run CV below 3%. Overlap does not prove equality either; it means the experiment cannot tell. Same-run comparison removes machine drift but does not remove sampling noise.
> Ref: rules/01_measurement.md, Key concepts (Statistics to read); Aula/class-01 deck, "Enough statistics to not fool yourself"; Akinshin, Pro .NET Benchmarking, ch 4 (Statistics for Performance Engineers)

## assumptions

Q: Fitting one CPE to $T(n) \approx K + \text{CPE}\cdot n$ assumes the cost per element is the same at every $n$ in the sweep. When does that assumption fail, and what follows?
- When $n$ is very large, because the fixed overhead $K$ grows with $n$ and so the fitted intercept turns negative
- When the loop is compiled at Tier1, because optimised code has a CPE that keeps falling as $n$ grows larger
- When the loop contains a branch, because a branch makes $T(n)$ quadratic in $n$ instead of linear in $n$
- When the working set outgrows a cache level inside the sweep (L2 to L3): the slope changes, so fit each plateau apart
<!-- YW5zOjM= -->
> The linear model holds only while every element costs the same, which requires the data to stay in one level of the memory hierarchy. Each time the array outgrows a cache the per-element cost steps up, so a single slope fitted across a knee averages two regimes. $K$ is fixed by definition, and neither tiering nor a branch makes the model quadratic.
> Ref: Aula/class-01 deck, "Definition: cycles per element (CPE)", "Worked example 7: solution"; rules/01_measurement.md, Key concepts (The memory-size sweep); CS:APP 3e §5.2

Q: BenchmarkDotNet's warm-up stage rests on the assumption that the measured iterations all run one stable version of the code. What does that assumption buy you?
- The measured code is the Tier1, PGO-optimised code that ships in steady state, not an average of two tiers
- The measured code is the Tier0 code, which is the version the user sees first and so the one that matters most
- The measured code runs with the garbage collector disabled, so that allocations no longer appear in the timing
- The measured code is precompiled ReadyToRun code, so the result no longer depends on the JIT in any way
<!-- YW5zOjA= -->
> A method starts at Tier0, may be instrumented for Dynamic PGO, and is recompiled at Tier1; OSR can switch a hot loop mid-run. Warm-up lets all of that settle so every measured iteration times the same, shipped program. Without it you average different programs and the number describes none of them. Warm-up does not turn off the GC or replace the JIT.
> Ref: rules/01_measurement.md, Key concepts (Tiered compilation and warm-up); Aula/class-01 deck, "Tiered compilation", "The life of one method"

## formal-results

Q: Let $\alpha \in (0,1)$ be the original time share of the part that is sped up by a factor $k \ge 1$, with the rest unaffected. Which statement of Amdahl's law is correct and complete?
- For every $k$, $S(k) = 1/(1-\alpha+\alpha k)$, which grows without bound as $k$ grows, and the rate of growth is set by $\alpha$
- For every $k$, $S(k) = 1/((1-\alpha)+\alpha/k) < 1/(1-\alpha)$, and $S(k)$ approaches $1/(1-\alpha)$ only in the limit $k \to \infty$
- For every $k$, $S(k) = 1/((1-\alpha)+\alpha/k) \le 1/\alpha$, with equality at $k = 2$, the point where both parts take equal time
- For every $k$, $S(k) = (1-\alpha)+\alpha/k$, which is below one and is read as the fraction of the old run time saved
<!-- YW5zOjE= -->
> The new time is $(1-\alpha) + \alpha/k$ of the old one, so $S(k) = 1/((1-\alpha)+\alpha/k)$; it rises with $k$ but is strictly below $1/(1-\alpha)$ for finite $k$ and tends to it as $k\to\infty$. The hypothesis "the rest is unaffected" is what makes $1-\alpha$ a hard floor. The last option is the new time fraction, not the speed-up, and the others misplace $k$ or the bound.
> Ref: Aula/class-01 deck, "Proposition 2 (Amdahl's law)", "Proposition 2: proof"; rules/01_measurement.md, Key concepts (Amdahl's law); CS:APP 3e §1.9.1

Q: A BenchmarkDotNet summary row reads Mean $= \mu$ and Error $= e$. Which statement says correctly what that pair asserts?
- About 99.9% of individual iterations took between $\mu - e$ and $\mu + e$, so $e$ is the spread of single runs
- The true mean lies in $[\mu - e, \mu + e]$ with certainty, because outliers have been removed before computing it
- $e$ equals the StdDev of the iterations, so $[\mu - e, \mu + e]$ holds about two thirds of all the measurements
- $[\mu - e, \mu + e]$ is a 99.9% confidence interval for the mean time, so $e$ is a half-width, not a spread
<!-- YW5zOjM= -->
> Error is half the width of the 99.9% confidence interval of the mean: a statement about where the mean is, not about where single iterations fall. The spread of iterations is StdDev. No interval is certain, and outlier removal does not make it so; it only drops points that would distort the estimate.
> Ref: rules/01_measurement.md, Key concepts (Statistics to read); Aula/class-01 deck, "Proposition 4 (what BenchmarkDotNet's Error is)", "Worked example 6: solution"

## empirics

Q: You sum an `int[]` while doubling its size from 4 KB to 1 GB and plot ns/element against working-set size. How does the course use this sweep, and what is its main caveat?
- Knees mark the empirical cache capacities; they sit a bit below nominal sizes because other data shares the caches
- Knees mark the points where the JIT switches tiers, so they move when the benchmark is run with tiering disabled
- Knees mark the size at which the GC starts gen2 collections, so they shift when `[MemoryDiagnoser]` is enabled
- Knees mark where the CPE model stops being linear in $n$, so they are artefacts and should be smoothed out
<!-- YW5zOjA= -->
> The instructions per element are the same at every size, so steps in ns/element come from the memory hierarchy: each knee is where the array stops fitting in a cache level. You match them to your CPU's published sizes; they appear a little early because the stack, code and other data also occupy the cache. They are the signal of the experiment, not noise to be smoothed.
> Ref: rules/01_measurement.md, Key concepts (The memory-size sweep); Aula/class-01 deck, "Worked example 7: solution"

Q: You want to test whether Dynamic PGO speeds up a method. Which BenchmarkDotNet design gives a valid A/B comparison?
- Run the benchmark twice on different days, once with `DOTNET_TieredPGO=0` in the shell, and compare the two Means
- Toggle PGO inside the `[Benchmark]` method on alternate invocations, so both settings share one process
- Add two jobs to one config, one with `DOTNET_TieredPGO=0` as an environment variable, and compare ratios per job
- Use `[IterationSetup]` to switch PGO before each iteration, so every other iteration measures the other setting
<!-- YW5zOjI= -->
> Each BenchmarkDotNet job is a separate process with its own environment, so two jobs in one run give a clean A/B of a runtime setting under the same machine conditions; with a baseline method you compare ratios per job. Runs on different days mix in drift. PGO is a process-wide runtime setting, so it cannot be flipped per invocation, and `[IterationSetup]` also turns off invocation batching.
> Ref: rules/01_measurement.md, Key concepts (BenchmarkDotNet model); Aula/class-01 deck, "Controlling the runtime from a benchmark"
