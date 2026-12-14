---
quiz: "Class 05 — Branch Prediction and Control Flow: foundations"
tags:
  foundations: "Foundations: speculation and how a branch-cost claim is built"
  formal-setup: "The predictor model: counters and history"
  conditions: "When branch-free code or sorting is valid and pays"
  assumptions: "Assumptions behind the cost model and what each buys"
  formal-results: "Stating the cost model and the counter results"
  empirics: "Measuring it: hardware counters, miss rates, threats"
---

## foundations

Q: A pipelined out-of-order core executes instructions past a branch whose condition is not yet computed. Why does that never change the program's visible result when the guess is wrong?
- The core always executes both paths of every branch in parallel and keeps the results of whichever path was correct
- Results commit in program order only after the branch resolves, so wrong-path work is discarded and never becomes visible
- The JIT inserts a fence after every data-dependent branch, so no instruction past it can start before the branch resolves
- The predictor is only consulted for branches it has seen before, so a new branch stalls the core until its condition is known
<!-- YW5zOjE= -->
> Speculation is safe because of in-order retirement: the reorder buffer commits results in program order, and anything fetched after a mispredicted branch is younger than it, so it is flushed before it commits. That is also why a miss costs roughly a pipeline length: all younger work is thrown away and refetched. Cores do not run both paths, the JIT inserts no fences, and every branch gets a prediction.
> Ref: rules/05_branch-prediction.md, Key concepts (Why prediction exists); Aula/class-05 deck, "Why branches cost: speculation and flush"; CS:APP 3e §5.7

Q: The course asks for evidence before you claim "this loop is slow because of branch mispredictions", with $\Delta$ the misprediction penalty in cycles and $f$ the clock rate. Which set of evidence does it require?
- The time on random data alone, since mispredictions are the only effect that can make a loop over random data slow
- A Release build and the C# source, since an `if` in a loop always compiles to a conditional jump that must be predicted
- The time on random and sorted data, since their gap (random time minus sorted) can only come from mispredictions and needs no listing
- The listing showing `jcc` not `cmov`, misses per op from counters, and a time gap near extra misses times $\Delta / f$
<!-- YW5zOjM= -->
> The claim has three parts: the mechanism must exist (a real branch in the listing; with `cmov` there is nothing to mispredict), the misses must be observed (hardware counters), and their size must explain the time (extra misses times the penalty $\Delta$, divided by the clock rate $f$, should match the random minus sorted gap). If the numbers disagree, the cost model or the code shape differs from what was assumed. An `if` may become `cmov`, and a random/sorted gap alone does not identify its cause.
> Ref: rules/05_branch-prediction.md, Learning goals, Key concepts (Measuring); Aula/class-05 deck, "PMU counters: counting mispredictions", "Profiling: finding the branch that hurts", "Lab brief"

## formal-setup

Q: Which description of the two-bit saturating counter used for branch prediction is correct?
- Two states, taken and not taken; it predicts the last outcome, so it flips after every single misprediction it makes
- Four states; it predicts taken in the upper two, and any misprediction resets it to the strongly opposite state
- Four states; it predicts taken in the upper two, and each outcome moves it one step its way, saturating at the ends
- Four states; it predicts the majority of the last two outcomes, and it breaks ties by predicting the branch not taken
<!-- YW5zOjI= -->
> The counter counts up on taken and down on not taken, one step at a time, and stays at the ends (saturates). The two upper states predict taken. The point of two bits is hysteresis: one surprise moves a strongly biased branch only to the weak state, so its prediction does not flip. The first option is the one-bit predictor, which flips on every miss, and resetting to the opposite extreme would make one surprise cost two misses.
> Ref: rules/05_branch-prediction.md, Key concepts (Predictors); Aula/class-05 deck, "Layer 2: the 2-bit saturating counter"; H&P 6e ch 3

Q: A branch's outcomes strictly alternate T, N, T, N, and so on. Compare a per-address two-bit counter with a predictor that indexes its counters by the branch address combined with recent global history.
- The two-bit counter misses about half the time, between weak and strong taken; the history predictor learns the period
- Both miss about half the time, since an alternating branch is taken with probability one half and so has no pattern
- Both reach close to zero misses, since the two-bit counter's hysteresis absorbs the alternation after a short warm-up
- The two-bit counter reaches zero misses, while the history predictor misses half, since history adds noise to it
<!-- YW5zOjA= -->
> A per-address counter only knows the bias, and this branch has none: it moves between weakly and strongly taken, predicts taken every time, and misses every N. History-based prediction sees the last outcomes, so "after T comes N" becomes its own counter entry and the pattern is learned. A 50% taken rate is not the same as no pattern: predictors learn patterns, but not random data.
> Ref: rules/05_branch-prediction.md, Key concepts (Predictors); Aula/class-05 deck, "Where a 2-bit counter fails: alternating outcomes", "Layer 4: correlation between branches"; H&P 6e ch 3

## conditions

Q: A compiler considers turning `x = c ? A : B` into a conditional move. Under which condition is that transformation allowed, by CS:APP's account of what compilers do?
- When the condition `c` is unpredictable (a frequent miss), since a conditional move is only legal where a branch misses
- When `A` and `B` are values of the same type and size, since the conditional move copies one register into another
- When the branch is inside a loop, since conditional moves only remove the cost of branches that execute many times
- When evaluating both `A` and `B` is cheap and safe (no fault, no side effect), since the select evaluates both first
<!-- YW5zOjM= -->
> A conditional move computes both values and then selects, so it is a valid replacement only if evaluating the unselected side cannot fault or have an effect (`p != null ? p.Value : 0` must stay a branch, since `p.Value` faults on null) and is cheap enough not to waste the gain. Predictability decides whether it pays, not whether it is legal; loops and operand types are not the condition.
> Ref: rules/05_branch-prediction.md, Key concepts (Conditional moves); Aula/class-05 deck, "When is branch-free better?"; CS:APP 3e §3.6.6

Q: A branchy pass over $n$ random elements has miss rate $p$ and penalty $\Delta$ cycles; sorting the data first makes $p \approx 0$. When does sorting pay off?
- When the saved misses over all passes, about $n\,p\,\Delta$ per pass, exceed the cost of the $O(n \log n)$ sort
- Whenever $p > 0$, since any misprediction costs a pipeline flush and the sort is done only once for the array
- When $n$ is small (about $n < \Delta$), since a short array is sorted in fewer cycles than one mispredicted branch
- Only when the pass is branch-free already, since sorting otherwise makes the branch more biased and harder to predict
<!-- YW5zOjA= -->
> Sorting turns a patternless branch into one with a single switch point, so the misses vanish, but the sort costs $O(n\log n)$ against a saving of about $n\,p\,\Delta$ cycles per pass. It pays when the pass is repeated, or when the order is useful anyway, and the comparison has to count the sort. A biased branch is easier to predict, not harder, and a branch-free pass has nothing to gain from sorting.
> Ref: rules/05_branch-prediction.md, Key concepts (Expected cost), Common pitfalls; Aula/class-05 deck, "Make the data predictable"

## assumptions

Q: A benchmark fills a 512-byte `byte[]` once with random values and runs the branchy "sum the elements $\ge 128$" loop over it millions of times. The measured miss rate is far below 0.5. Which assumption of the experiment failed?
- That the JIT emitted a branch: small arrays are always if-converted to `cmov`, so the loop has no branch at all
- That the core has a branch predictor at all: arrays under one cache line skip prediction and run without a branch
- That the branch sees no pattern: the same short sequence is replayed, and long-history predictors can learn it
- That the random generator is uniform: `Random` returns values under 128 more often for short arrays of bytes
<!-- YW5zOjI= -->
> $p \approx 0.5$ assumes each outcome is unpredictable from the past. Replaying one short array makes the outcome sequence periodic, and modern predictors with long histories and several tables learn surprisingly long patterns, so the benchmark measures a trained predictor rather than random input. Use an array large enough that the sequence cannot be learned. If-conversion depends on code shape, not array size, and 512 bytes span several cache lines.
> Ref: rules/05_branch-prediction.md, Common pitfalls; Aula/class-05 deck, "Threats to validity for branch benchmarks", "Pitfalls (3): data and measurement"; Fog MA §3

Q: A `switch` on an opcode is replaced by a lookup table, `PrecTable[(int)op]`, turning control flow into a memory access. Which assumption does that gain rest on, and what breaks when it is dropped?
- That the opcodes arrive sorted: with random opcodes the table load is mispredicted, just like a jump table
- That the table stays in cache: a large table evicts hot data and trades mispredictions for cache misses
- That the table is a `static readonly` array: a span property allocates a new array on every call to it
- That the opcode values are dense: with gaps, the table lookup itself compiles back into a compare chain
<!-- YW5zOjE= -->
> A load has no prediction and no flush, so a table removes the misprediction whatever the order of the inputs; its cost is cache space. While the table is small and hot that is cheap, but a large table competes with the data and the misses it causes can exceed the mispredictions it removed (Class 06). The `ReadOnlySpan<byte> => new byte[] {...}` pattern points into the assembly's data and does not allocate, and a table with gaps just holds filler entries.
> Ref: rules/05_branch-prediction.md, Key concepts (Branch-free formulations); Aula/class-05 deck, "Real listings: switch vs. a lookup table"

## formal-results

Q: A branch executes $n$ times with miss rate $p$ and a penalty of $P$ cycles per miss. Which statement of the expected cost is correct and complete?
- Extra cycles $\approx n\,p\,P$, $p$ being the miss rate on this data: about $P/2$ per element for a patternless 50/50 branch
- Extra cycles $\approx n\,q\,P$, with $q$ the probability the branch is taken, so a branch taken 90% of the time costs the most
- Extra cycles $\approx n\,p\,P/2$, since only half of a flushed pipeline needs refilling after the branch has been resolved
- Extra cycles $\approx n\,p^2 P$, since a miss costs a penalty only when the previous prediction for the branch also missed
<!-- YW5zOjA= -->
> Each miss flushes roughly the pipeline, $P$ cycles (Fog: about 15-20 on recent Intel cores), and there are $n\,p$ misses. The rate $p$ is a property of the predictor on the data, not of the taken probability: a 90%-taken branch with a pattern can have $p \approx 0$, while a patternless 50/50 branch has $p \approx 0.5$ and pays about $P/2$ per element. The penalty is not halved, and a miss costs whatever happened before it.
> Ref: rules/05_branch-prediction.md, Key concepts (Expected cost); Aula/class-05 deck, "Proposition 1: expected time of a predicted branch", "Worked example 4: what a random branch costs per element"; CS:APP 3e §5.11.2

Q: A loop branch is taken $m$ times and then not taken once, and this pass repeats. Which statement about the steady-state misses per pass of a per-address predictor is correct and complete?
- For every $m \ge 1$, a two-bit counter misses twice per pass, at the exit and at the re-entry, like a one-bit predictor
- For every $m \ge 1$, a two-bit counter misses zero times per pass once it has trained, since it learns the period $m+1$
- For every $m \ge 1$, a two-bit counter misses once per pass, at the exit; a one-bit one misses twice, exit and re-entry
- For $m \ge 4$ only, a two-bit counter misses once per pass; below that it misses at every not-taken and every re-entry
<!-- YW5zOjI= -->
> In steady state the counter sits at strongly taken. The exit (N) is mispredicted and moves it to weakly taken, which still predicts taken, so the re-entry is correct and returns it to strongly taken: one miss per pass, for any $m \ge 1$. A one-bit predictor flips at the exit and then mispredicts the re-entry too. Learning the period needs history, which a per-address counter does not have.
> Ref: rules/05_branch-prediction.md, Key concepts (Predictors); Aula/class-05 deck, "Layer 2: the 2-bit saturating counter", "Proposition 2: one miss per pass for a loop branch"; H&P 6e ch 3

## empirics

Q: `perf stat -e branches,branch-misses` reports $M$ misses and $B$ branches for the branchy loop on random bytes, and you compute $p = M/B$. What is wrong with reading that $p$ as the miss rate of the data-dependent branch?
- Nothing is wrong: `perf stat` counts only conditional branches whose outcome depends on loaded data, by design
- $B$ also counts the loop's back-edge and other branches, nearly always predicted, so $M/B$ understates the rate
- $M$ also counts misses in the JIT compiler's own code, so $M/B$ overstates the rate unless the run is very long
- $B$ counts each branch once per pipeline flush, not once per execution, so $M/B$ is the flush rate instead
<!-- YW5zOjE= -->
> The counters see every branch retired, including the loop's back-edge, which is almost always predicted. With one data branch and one back-edge per element, $B$ is about twice the data branch's count and $M/B$ comes out near 0.25 rather than 0.5. Divide the misses by the number of executions of the data branch, or compare variants. The JIT's warm-up misses are amortised in a long run, and branches are counted per execution.
> Ref: rules/05_branch-prediction.md, Key concepts (Measuring); Aula/class-05 deck, "PMU counters: counting mispredictions"

Q: You run the lab with `[HardwareCounters(HardwareCounter.BranchMispredictions)]` on a cloud VM ($\Delta$ denotes the misprediction penalty in cycles) and the counter columns are missing or zero. What does the course say to do?
- Report the zeros as the result, since a VM runs on server cores whose predictors make no mispredictions at all
- Replace the counters with the random-minus-sorted time gap divided by $\Delta$, since that equals the misses exactly
- Rerun with more iterations, since the counters appear only once BenchmarkDotNet has collected enough samples
- Run on bare metal (on Windows as administrator), or with `perf stat` where the PMU is exposed, and report it
<!-- YW5zOjM= -->
> Hardware counters read the CPU's performance-monitoring unit. Many VMs and some laptops do not virtualise or expose it, and on Windows BenchmarkDotNet reads it through ETW, which needs an elevated process. The fix is an environment that exposes the PMU, and if none is available the report must say so. A time gap can be checked against misses times the penalty, but it is not a measurement of misses, and iteration count does not make missing counters appear.
> Ref: rules/05_branch-prediction.md, Key concepts (Measuring); Aula/class-05 deck, "PMU counters: counting mispredictions", "Pitfalls (3): data and measurement"
