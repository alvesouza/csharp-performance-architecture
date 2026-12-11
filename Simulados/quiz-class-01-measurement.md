---
quiz: "Class 01 — Measurement and the Performance Model: concepts"
tags:
  perf-model: "Performance model: CPE, Amdahl, latency vs. throughput"
  jit-noise: "Noise, tiered JIT and Stopwatch pitfalls"
  bdn: "BenchmarkDotNet and reading its statistics"
---

## perf-model

Q: For a loop over $n$ elements, run time is modelled as $T(n) \approx a + \text{CPE}\cdot n$. What does CPE represent in this model?
- The fixed overhead of calling the loop, paid once no matter how many elements it processes
- The steady-state cost per element, read as the slope of run time against the element count
- The total number of cycles the loop needs, divided by the clock frequency of the running core
- The number of elements the core processes in parallel once the loop is fully pipelined
<!-- YW5zOjE= -->
> CPE is the slope of $T(n)$: the cost each extra element adds once the loop is in steady state. The fixed overhead (call, setup, loop exit) is the intercept $a$, not CPE — confusing the two is the most common misreading of the model.
> Ref: rules/01_measurement.md, Key concepts (Cycles per element); CS:APP 3e §5.2

Q: Amdahl's law says that if a fraction $\alpha$ of run time is sped up by a factor $k$, the overall speedup can never exceed $S_\infty = 1/(1-\alpha)$. What is the practical lesson of that ceiling?
- Even an infinitely fast fix to one part is capped by the share of time it leaves untouched
- With a large enough factor k, any optimisation eventually gives an unbounded overall speedup
- The overall speedup equals k whenever the optimised part is more than half of the run time
- The ceiling depends only on k, so the size of the optimised fraction matters little in practice
<!-- YW5zOjA= -->
> The untouched fraction $1-\alpha$ is still paid in full, so it bounds the speedup however large $k$ gets. That is why you profile first and optimise the part with the large $\alpha$; a $10\times$ win on 5% of the time buys under 5%. The ceiling depends on $\alpha$, not on $k$.
> Ref: rules/01_measurement.md, Key concepts (Amdahl's law); CS:APP 3e §1.9

Q: Which statement correctly distinguishes latency from throughput?
- Throughput is always the reciprocal of latency, so lowering one is the same as raising the other
- Latency counts operations completed per second, while throughput is the time one call takes
- Latency is the time for one operation end to end; throughput is operations completed per unit time
- They differ only in units, so pipelined hardware always improves both of them by the same factor
<!-- YW5zOjI= -->
> Latency is the start-to-finish time of one operation; throughput is how many operations complete per unit time when many are in flight. Pipelined hardware overlaps operations, so throughput rises without latency falling — which is exactly why throughput is not simply 1/latency.
> Ref: rules/01_measurement.md, Key concepts (Latency vs. throughput); CS:APP 3e §5.2

Q: You compare two loop versions measured on different days on the same laptop. Why is CPE a more robust unit for that comparison than ns/element?
- It includes the fixed setup overhead, so it captures call costs that ns/element leaves out
- It is read from the operating system timer, which has finer resolution than a Stopwatch
- It grows with the number of elements, so it exposes the algorithm's big-O directly in the data
- It is counted in cycles, so it does not move when turbo or power states change the clock
<!-- YW5zOjM= -->
> ns/element equals CPE divided by the clock frequency, and the frequency is not constant (turbo, thermal throttling, power plans). Counting in cycles removes that factor. CPE is the slope, so it excludes the fixed overhead and is independent of $n$ — the opposite of the first and third options.
> Ref: rules/01_measurement.md, Key concepts (Cycles per element); CS:APP 3e §5.2

## jit-noise

Q: In current .NET, why do the first calls to a method not represent its steady-state performance?
- They run Tier0 code, compiled fast with few optimisations, before the method is recompiled at Tier1
- They run fully optimised Tier1 code, which is later swapped for slower but smaller Tier0 code
- The garbage collector is disabled during startup, so early calls skip allocation costs entirely
- The runtime interprets the IL line by line for the first calls and compiles only after a full GC
<!-- YW5zOjA= -->
> With tiered compilation a method starts as quickly compiled Tier0 code and is recompiled at Tier1 after enough calls; since .NET 8 Dynamic PGO also profiles it in between, and OSR can promote loops mid-run. The order is Tier0 first, Tier1 later, so early timings average two different programs.
> Ref: rules/01_measurement.md, Key concepts (Tiered compilation and warm-up); Watson 2e ch 1

Q: A `Stopwatch` loop calls `Sum(data)` 100 times and throws the returned value away. What specific risk does discarding the result create?
- The timer overflows because nothing is returned, so the elapsed time wraps to a small value
- The runtime moves the loop to another core, so the measured time includes a thread migration
- The JIT may prove the result unused and remove the work, so the loop ends up timing very little
- The garbage collector must reclaim each discarded result, so the loop mostly times collections
<!-- YW5zOjI= -->
> An unused result invites dead-code elimination, especially after inlining: the measured loop may no longer do the work. BenchmarkDotNet avoids this by consuming the value a `[Benchmark]` method returns. An `int` result is not a heap object, so the GC option is a distractor.
> Ref: rules/01_measurement.md, Key concepts (Why a Stopwatch loop lies); Watson 2e ch 1

Q: A benchmark's iterations fall into two separate clusters of times instead of one spread. What response does the course recommend?
- Report the mean of both clusters, since averaging many iterations cancels the difference out
- Treat it as a sign of two code versions or memory placements and investigate before reporting
- Drop the slower cluster as outliers, since only the fastest iterations reflect the true cost
- Report the Mean instead of the Median, since the mean is the statistic that resists a long tail
<!-- YW5zOjE= -->
> A multimodal result usually means two different things were measured — for example two JIT tiers or two memory placements — so averaging hides the effect instead of measuring it. The last option inverts the rule: the median, not the mean, resists the long right tail that GC pauses and interrupts create.
> Ref: rules/01_measurement.md, Key concepts (Statistics to read); Watson 2e ch 1

## bdn

Q: In a BenchmarkDotNet summary table, what does the Error column report?
- The standard deviation of the measured iterations around the mean, in the same time unit
- The gap between the slowest and the fastest iteration once all outliers have been removed
- The share of iterations BenchmarkDotNet dropped as outliers, shown as a fraction of the run
- Half the width of the 99.9% confidence interval of the mean, in the same time unit as the mean
<!-- YW5zOjM= -->
> Error is the half-width of the 99.9% confidence interval of the mean. Dispersion between iterations is a different column, StdDev — the tempting confusion. Two means differ meaningfully only when their intervals are clearly apart.
> Ref: rules/01_measurement.md, Key concepts (Statistics to read); Watson 2e ch 1

Q: Why is the Ratio column against a `Baseline = true` method in one run more trustworthy than two Means taken from runs on different days?
- Both methods share one machine state, clock and runtime, so the noise they share cancels out
- The ratio is computed in cycles rather than nanoseconds, so no source of noise can affect it
- The ratio is built from medians, which BenchmarkDotNet never shows for a single method alone
- The ratio takes the JIT out of the measurement, since the baseline always runs as Tier0 code
<!-- YW5zOjA= -->
> Methods measured in the same run see the same CPU frequency, background load, runtime version and power state, so those effects largely cancel in the ratio. Two runs on different days can differ in all of them. The ratio is still a ratio of times, not of cycles, and still subject to residual noise — it is reported with RatioSD.
> Ref: rules/01_measurement.md, Key concepts (BenchmarkDotNet model); Watson 2e ch 1

Q: A colleague puts `[IterationSetup]` on a microbenchmark that runs about 20 ns per call, to refill its input array before each iteration. What does that cost?
- Nothing, because BenchmarkDotNet subtracts the setup time from every measured invocation
- The benchmark looks faster, since freshly written data keeps every element in the L1 cache
- Invocation batching is switched off, so timer overhead swamps the tiny per-call measurement
- The JIT recompiles the method at Tier0 before every iteration, so it never reaches Tier1
<!-- YW5zOjI= -->
> `[IterationSetup]` disables BenchmarkDotNet's invocation batching, so each iteration is a single short invocation and the timer's own overhead dominates. The course reserves it for benchmarks of 100 ms or more per invocation; for anything shorter, prepare data in `[GlobalSetup]`.
> Ref: rules/01_measurement.md, Common pitfalls and Key concepts (BenchmarkDotNet model); Watson 2e ch 1
