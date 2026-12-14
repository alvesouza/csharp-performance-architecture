---
quiz: "Class 05 — Branch Prediction and Control Flow: concepts"
tags:
  foundations: "Foundations: the cost model of a predicted branch"
  prediction: "Speculation, predictors and the misprediction cost"
  branch-free: "Conditional moves, masks, jump tables"
  cold-paths: "Exceptions and cold paths"
---

## foundations

Q: A branch is timed on data it predicts perfectly ($T_{OK}$ per execution) and on random data with miss rate $p = 1/2$ ($T_{ran}$). Under the model $T_{avg}(p) = T_{OK} + p\,T_{MP}$, what is the penalty $T_{MP}$, and what does the inference rest on?
- $T_{MP} = T_{ran} - T_{OK}$; it fails only if the predictor learns the random data, which it does within a few passes
- $T_{MP} = (T_{ran} - T_{OK})/2$; it needs times in ns converted with the base clock, since cycles vary with turbo
- $T_{MP} = 2(T_{ran} - T_{OK})$; it assumes a constant penalty and non-overlapping misses, measured in real cycles
- $T_{MP} = 2\,T_{ran} - T_{OK}$; it assumes the branch is the loop's only instruction, so loop overhead must be zero
<!-- YW5zOjI= -->
> The expectation is $(1-p)T_{OK} + p(T_{OK}+T_{MP}) = T_{OK} + pT_{MP}$; at $p=1/2$, $T_{ran} = T_{OK} + T_{MP}/2$, so $T_{MP} = 2(T_{ran}-T_{OK})$. CS:APP's `absdiff` on Haswell: $T_{OK}\approx 8$, $T_{ran}\approx 17.5$ gives $T_{MP}\approx 19$ cycles. The model assumes a constant penalty, misses that do not overlap, and a miss rate that belongs to predictor × data; and time must be converted to cycles with the *actual* clock, not the base clock.
> Ref: Aula/class-05 deck, "Assumptions behind the model", "Proposition 1: expected time of a predicted branch", "Corollary: inferring the penalty from two timings"; rules/05_branch-prediction.md, Key concepts (Expected cost); CS:APP 3e §3.6.6

Q: A branchy version costs $T_{OK} + p\,P$ per execution (miss rate $p$, penalty $P$) and a branch-free rewrite costs a constant $T_C > T_{OK}$. When does the rewrite win?
- When $p > (T_C - T_{OK})/P$; with $P = 17$, one extra cycle of work puts the break-even near 6%
- When $p < (T_C - T_{OK})/P$; a rarely missed branch leaves the most room for the cheaper select
- When $p > T_C/(T_{OK} + P)$; the penalty and the predicted cost share the same denominator here
- Always, once $P > T_C$; a branch-free loop cannot lose to a branch whose penalty exceeds its cost
<!-- YW5zOjA= -->
> $T_C < T_{OK} + pP \iff p > p^* = (T_C - T_{OK})/P$, dividing by $P > 0$. $T_C - T_{OK}$ is the extra work of computing both sides (plus any lengthened chain): one cycle gives $p^* = 1/17 \approx 5.9\%$, two give 11.8%. Random 50/50 data is far above $p^*$; a check that fails 0.1% of the time is far below, so making it branch-free makes it slower.
> Ref: Aula/class-05 deck, "Proposition 4: break-even miss rate for branch-free code", "Break-even in a picture", "When is branch-free better?"; rules/05_branch-prediction.md, Key concepts (Conditional moves)

## prediction

Q: Why does a mispredicted branch cost roughly the length of the pipeline in wasted cycles?
- The core must wait for the branch condition before fetching anything, on every branch it meets
- The speculative work after the branch is discarded and fetch restarts from the correct target
- The branch target buffer must be cleared and rebuilt from scratch after every wrong prediction
- The operating system handles the misprediction as a fault and returns after reloading the page
<!-- YW5zOjE= -->
> The front end predicts and runs ahead speculatively; on a wrong guess every younger instruction in flight is squashed and fetch restarts at the right target. An out-of-order core resolves branches late, so dozens of instructions may be lost. Fog measured 15–20 cycles on the Skylake/"Lake" family that includes the course's i7-9750H: on random data that is 7.5–10 extra cycles per element, more than the useful work.
> Ref: Aula/class-05 deck, "Why branches cost: speculation and flush", "Motivation: what is at stake per element"; rules/05_branch-prediction.md, Key concepts (Why prediction exists); Fog, microarchitecture §3.8

Q: A table of two-bit saturating counters, indexed by branch address, predicts which kind of branch well?
- Branches that strictly alternate taken and not-taken, since the counter flips every time
- Branches on random data with a 50/50 split, since the counter averages the outcomes out
- Indirect branches through a jump table, since the counter stores the most recent target
- Strongly biased branches such as loop exits, since one surprise does not flip the guess
<!-- YW5zOjM= -->
> A two-bit counter needs two surprises in a row to change its prediction, so a loop branch costs one miss per pass, not two as with a 1-bit predictor. Alternating outcomes defeat it (they need a history-based, two-level predictor), and random 50/50 data defeats every predictor: if outcomes are independent with $P(\text{taken}) = q$, no predictor misses less than $\min(q, 1-q)$.
> Ref: Aula/class-05 deck, "Layer 2: the 2-bit saturating counter", "Proposition 2: one miss per pass for a loop branch", "Proposition 3: no predictor beats random data"; rules/05_branch-prediction.md, Key concepts (Predictors)

## branch-free

Q: What does a conditional move (`cmov` on x86, `csel` on Arm64) do differently from a branch?
- It predicts both paths at once and keeps whichever prediction later turns out to be right
- It skips the work of the side not selected, so it is always cheaper than a correct branch
- It computes both values and selects one with no prediction, so it has no misprediction penalty
- It moves the condition test into the branch target buffer, so the front end resolves it early
<!-- YW5zOjI= -->
> A conditional move turns a control dependency into a data dependency: both values are computed and the condition selects one, so nothing is predicted and nothing can be mispredicted. The price is that both sides always execute and the select waits for its inputs. Compilers use it only when both sides are cheap and safe to evaluate (no fault, no side effect).
> Ref: Aula/class-05 deck, "Machine level: conditional jump vs. conditional move", "Control dependency vs. data dependency"; rules/05_branch-prediction.md, Key concepts (Conditional moves); CS:APP 3e §3.6.6

Q: When can replacing a well-predicted branch with a conditional move make a loop slower?
- When the select sits on a loop-carried chain, turning a free predicted branch into latency
- When the data are random, since a cmov then mispredicts about half the time like a branch
- When both sides are cheap, since a cmov must flush the pipeline before evaluating each side
- When the loop is short, since cmov appears only in Tier0 code and never in Tier1 listings
<!-- YW5zOjA= -->
> A predicted branch lets the core run ahead for free; a select must wait for its condition and inputs, so in a reduction like `best = a[i] > best ? a[i] : best` it adds latency to the chain every iteration. More generally, on predictable data you pay $T_C$ every time to save $pP \approx 0$: the course's mask version was 1.67× slower than the branch on sorted bytes. Random data is where branch-free code wins.
> Ref: Aula/class-05 deck, "Pitfalls (2): branch-free is not free", "When is branch-free better?"; rules/05_branch-prediction.md, Common pitfalls; CS:APP 3e §3.6.6

Q: On the course's i7-9750H (.NET 10), `Branchy` (`if (b >= 128) sum += b;`), `BranchFree` (mask `(127 - b) >> 31`) and `Ternary` (`sum += b >= 128 ? b : 0;`) summed $2^{20}$ bytes, random and then sorted. What did BenchmarkDotNet show?
- All three ran equally fast on both inputs, because the JIT turned each of the three forms into a `cmov`
- `Branchy` and `Ternary` were about 5× slower on random data; `BranchFree` stayed near 2.2 ms on both
- `BranchFree` was the fastest on both inputs, because a mask costs less than a correctly predicted branch
- `Ternary` stayed flat like `BranchFree`, since a ternary always compiles to `cmov`; only `Branchy` varied
<!-- YW5zOjE= -->
> `Branchy`: 7.21 ms random, 1.33 ms sorted; `Ternary`: 8.36 and 1.59 ms; `BranchFree`: 2.15 and 2.21 ms. The listing explains it: inside this loop the ternary was *not* if-converted and keeps a data-dependent `jl`, while a stand-alone `x > y ? x : y` did become `cmovg`. The mask wins on random data (Ratio 0.30) and loses on sorted data (1.67). "Ternary means cmov" is a heuristic of one JIT version in one context; the listing is the evidence.
> Ref: Aula/class-05 deck, "Real listings: BranchFree vs. Ternary (loop bodies)", "Worked example 7: did the JIT emit cmov?", "Results: BranchBenchmarks on an Intel Core i7-9750H"; rules/05_branch-prediction.md, Common pitfalls

Q: Why can a dense `switch` over integers still be costly when its input values are random?
- It compiles to a chain of conditional branches that the JIT orders by case number
- It allocates a delegate per case, so each iteration pays an allocation and a GC check
- It compiles to a jump table, an indirect branch whose random targets defeat its predictor
- It becomes a lookup table in memory, which needs a page fault on every single access
<!-- YW5zOjI= -->
> A dense `switch` became a jump table on .NET 10: one *indirect* branch whose target the indirect predictor guesses from history, and random case values defeat it. A lookup table of values (`CatTable[b & 7]` as a `ReadOnlySpan<byte>` property) is one load with no branch and no bounds check (`& 7` proves the index). A small 4-case switch compiled instead to a bit test and two conditional jumps.
> Ref: Aula/class-05 deck, "Real listings: switch vs. a lookup table", "Layer 5: targets — BTB, indirect predictor, return stack"; rules/05_branch-prediction.md, Key concepts (Branch-free formulations)

## cold-paths

Q: Why is a `try`/`catch` block nearly free while a `throw` is expensive?
- Catching costs nothing while nothing throws; a throw captures a stack trace and unwinds frames
- Entering a try block saves every register, but a later throw can reuse that saved state
- The try block turns off inlining for its method, while a throw only adds one extra branch
- Catch handlers are compiled lazily at Tier0, so the cost appears only when a throw arrives
<!-- YW5zOjA= -->
> A protected region is described by tables, not instructions, so entering it costs nothing at run time. A `throw` allocates, captures a stack trace and unwinds in two passes through the runtime, far more than a mispredicted branch. Keep the throw in a cold `[DoesNotReturn]` helper: the JIT lays such blocks out of line and the hot method stays small.
> Ref: Aula/class-05 deck, "Exceptions are not control flow", "Throw helpers and block layout"; rules/05_branch-prediction.md, Key concepts (Exceptions); Richter 4e ch 20

Q: A hot parsing loop reads user input where many strings are invalid, calling `int.Parse` inside a `try`/`catch`. What does the course recommend?
- Keep the try block but move the catch to the caller, so the hot loop contains no handler
- Replace the catch with a filter clause, since exception filters skip the stack unwinding
- Pre-validate each string with a regular expression, since a failed match is always cheap
- Use int.TryParse, since a failure is then an ordinary return value instead of a throw
<!-- YW5zOjM= -->
> When failure is an expected outcome, every invalid string pays the full throw cost wherever the handler sits. Measured in the deck's parse benchmark: the `Parse` + `catch` version was 15.85× slower than `TryParse` and allocated 488,640 B per operation, against none. `TryParse`/`TryGetValue`/`TryAdd` turn failure into a predictable branch.
> Ref: Aula/class-05 deck, "Exceptions are not control flow", "Exercise 3: answer", "Pitfalls (3): data and measurement"; rules/05_branch-prediction.md, Common pitfalls; Richter 4e ch 20
