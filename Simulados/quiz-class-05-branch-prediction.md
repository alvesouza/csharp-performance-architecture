---
quiz: "Class 05 — Branch Prediction and Control Flow: concepts"
tags:
  prediction: "Speculation, predictors and the misprediction cost"
  branch-free: "Conditional moves, masks, jump tables"
  cold-paths: "Exceptions and cold paths"
---

## prediction

Q: Why does a mispredicted branch cost roughly the length of the pipeline in wasted cycles?
- The core must wait for the branch condition before fetching anything, on every branch it meets
- The speculative work after the branch is discarded and fetch restarts from the correct target
- The branch target buffer must be cleared and rebuilt from scratch after every wrong prediction
- The operating system handles the misprediction as a fault and returns after reloading the page
<!-- YW5zOjE= -->
> The front end predicts and runs ahead speculatively, so on a wrong guess every younger instruction already in flight is thrown away and fetching restarts at the right target — refilling the pipeline. Waiting on every branch is exactly what prediction avoids. Fog measures about 15–20 cycles on recent Intel cores and about 18 on AMD Zen 1–3.
> Ref: rules/05_branch-prediction.md, Key concepts (Why prediction exists); Fog MA §3

Q: A table of two-bit saturating counters, indexed by branch address, predicts which kind of branch well?
- Branches that strictly alternate taken and not-taken, since the counter flips every time
- Branches on random data with a 50/50 split, since the counter averages the outcomes out
- Indirect branches through a jump table, since the counter stores the most recent target
- Strongly biased branches such as loop exits, since one surprise does not flip the guess
<!-- YW5zOjM= -->
> A two-bit counter needs two surprises in a row to change its prediction, so a biased branch (a loop exit, an error check) costs one miss per surprise, not two. A random 50/50 branch defeats it — about every second guess is wrong — and indirect targets are predicted by the BTB and indirect predictor, not by counters.
> Ref: rules/05_branch-prediction.md, Key concepts (Predictors); Fog MA §3

Q: A loop sums the elements $\ge 128$ of a `byte[]` with an `if`, and the JIT emitted a real branch. It runs much faster on the same bytes sorted than on them in random order. Why?
- Sorted data switches outcome once, so prediction is nearly perfect; random data misses half
- Sorted data has a smaller cache footprint, so the loads hit L1 instead of going to DRAM
- Sorting lets the JIT drop the bounds checks, since it can prove the values are monotonic
- Sorted data lets the core skip the rest of the array once the threshold has been crossed
<!-- YW5zOjA= -->
> Same instructions, same bytes, same footprint: only the branch pattern differs. Sorted input flips the outcome once in the whole array ($p \approx 0$); random input gives $p \approx 0.5$, so each element pays about half the penalty — extra cycles $\approx n \cdot p \cdot P$. The core still visits every element.
> Ref: rules/05_branch-prediction.md, Key concepts (Expected cost); CS:APP 3e §5.11

Q: What does the branch target buffer (BTB) predict?
- Whether a conditional branch is taken, from a two-bit counter indexed by its address
- The return address of a ret instruction, from a stack of the most recent call sites
- Where a taken or indirect branch goes, before the instruction has even been decoded
- Which execution port a branch micro-op should be dispatched to in the next cycle
<!-- YW5zOjI= -->
> The BTB predicts the target of taken and indirect branches so the front end can keep fetching. The taken/not-taken direction comes from the counters and history tables, and `ret` targets come from the separate return stack buffer — the tempting confusion.
> Ref: rules/05_branch-prediction.md, Key concepts (Predictors); Fog MA §3

## branch-free

Q: What does a conditional move (`cmov` on x86, `csel` on Arm64) do differently from a branch?
- It predicts both paths at once and keeps whichever prediction later turns out to be right
- It skips the work of the side not selected, so it is always cheaper than a correct branch
- It moves the condition test into the branch target buffer, so the front end resolves it early
- It computes both values and selects one with no prediction, so it has no misprediction penalty
<!-- YW5zOjM= -->
> A conditional move has no control dependency: both values are computed and the result is selected by the condition, so nothing is predicted and nothing can be mispredicted. The price is that both sides always execute and the select joins the data dependency chain — the opposite of skipping work.
> Ref: rules/05_branch-prediction.md, Key concepts (Conditional moves); CS:APP 3e §3.6

Q: When can replacing a well-predicted branch with a conditional move make a loop slower?
- When the select sits on a loop-carried chain, turning a free predicted branch into latency
- When the data are random, since a cmov then mispredicts about half the time like a branch
- When both sides are cheap, since a cmov must flush the pipeline before evaluating each side
- When the loop is short, since cmov appears only in Tier0 code and never in Tier1 listings
<!-- YW5zOjA= -->
> A predicted branch lets the core run ahead for free; a `cmov` must wait for its condition and inputs, so in a reduction it adds its latency to the critical path every iteration (class 04). Random data is precisely where `cmov` wins, because it cannot mispredict at all.
> Ref: rules/05_branch-prediction.md, Key concepts (Conditional moves) and Common pitfalls; CS:APP 3e §3.6

Q: In the lab, `sum += b >= 128 ? b : 0;` over a `byte[]` runs equally fast on random and on sorted data. What is the most likely explanation to check first?
- The hardware counters are off, so BenchmarkDotNet reports the same time for both inputs
- The JIT if-converted the ternary into a cmov, so neither input pays any misprediction
- The sorted array is copied on each iteration, so the copy hides the gain from prediction
- The predictor learned the random data, since Random repeats its output every 256 bytes
<!-- YW5zOjE= -->
> RyuJIT if-converts simple ternaries into `cmov`/`csel`; then the miss rate is zero for both inputs and the gap disappears. Confirm it in the `[DisassemblyDiagnoser]` listing (`jcc` vs. `cmov`). Hardware counters add columns, they do not change timings, and the data are prepared once in `[GlobalSetup]`.
> Ref: rules/05_branch-prediction.md, Key concepts (Conditional moves) and Common pitfalls; CS:APP 3e §3.6

Q: Why can a dense `switch` over integers still be costly when its input values are random?
- It compiles to a chain of conditional branches that the JIT orders by case number
- It allocates a delegate per case, so each iteration pays an allocation and a GC check
- It compiles to a jump table, an indirect branch whose random targets defeat its predictor
- It becomes a lookup table in memory, which needs a page fault on every single access
<!-- YW5zOjI= -->
> A dense `switch` becomes a jump table, `jmp [table + 8*op]`: one indirect branch whose target is predicted from history. Random case values defeat that prediction just as random data defeats a conditional branch. A lookup table of values (not targets) would avoid the misprediction, at the cost of cache space.
> Ref: rules/05_branch-prediction.md, Key concepts (Branch-free formulations); Fog MA §3

## cold-paths

Q: Why is a `try`/`catch` block nearly free while a `throw` is expensive?
- Catching costs nothing while nothing throws; a throw captures a stack trace and unwinds frames
- Entering a try block saves every register, but a later throw can reuse that saved state
- The try block turns off inlining for its method, while a throw only adds one extra branch
- Catch handlers are compiled lazily at Tier0, so the cost appears only when a throw arrives
<!-- YW5zOjA= -->
> Entering a protected region costs essentially nothing at run time; the cost is paid only when an exception is thrown — allocation, stack-trace capture and two-pass unwinding through the runtime. That is why exceptions belong to exceptional cases, kept in cold `[DoesNotReturn]` helpers.
> Ref: rules/05_branch-prediction.md, Key concepts (Exceptions); Richter 4e ch 20

Q: A hot parsing loop reads user input where many strings are invalid, calling `int.Parse` inside a `try`/`catch`. What does the course recommend?
- Keep the try block but move the catch to the caller, so the hot loop contains no handler
- Replace the catch with a filter clause, since exception filters skip the stack unwinding
- Pre-validate each string with a regular expression, since a failed match is always cheap
- Use int.TryParse, since a failure is then an ordinary return value instead of a throw
<!-- YW5zOjM= -->
> When failure is an expected outcome, every invalid string pays the full throw cost wherever the handler sits. `TryParse`/`TryGetValue`/`TryAdd` report failure as a return value. Moving the catch elsewhere or filtering it does not avoid the throw itself.
> Ref: rules/05_branch-prediction.md, Key concepts (Exceptions) and Common pitfalls; Richter 4e ch 20
