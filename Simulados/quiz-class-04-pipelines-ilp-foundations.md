---
quiz: "Class 04 — Pipelines, ILP and the Optimisation Playbook: foundations"
tags:
  foundations: "Foundations: what limits a loop and how to argue it"
  formal-setup: "The cost model: latency, issue time, capacity, critical path"
  conditions: "When a loop transformation is valid and when checks go"
  assumptions: "Assumptions behind the bounds and what each buys"
  formal-results: "Stating the accumulator and memory-chain bounds"
  empirics: "Measuring it: CPE, array size, listings"
---

## foundations

Q: The course predicts a loop's cycles per element (CPE) from two bounds: the latency of its loop-carried chain and the throughput of each resource it uses (units, loads). How do the two combine?
- CPE is at least the larger of the two: the chain latency per iteration and each resource's work divided by its capacity
- CPE is the sum of the two, since the core first waits for the chain and then for the units in every single iteration
- CPE is at least the smaller of the two, since the out-of-order core overlaps the chain with the work of the units
- CPE equals the instruction count per element divided by the decode width, since every instruction costs one slot
<!-- YW5zOjA= -->
> Both are lower bounds, so the loop is limited by whichever is tighter: a dependency chain cannot go faster than its latency however many units are free, and independent work cannot go faster than the units can start it. The out-of-order core overlaps the two, so they do not add. Counting instructions ignores both: a loop runs at the speed of its longest chain, not at the count of its instructions.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds); Aula/class-04 deck, "Proposition: the latency bound", "Proposition: the throughput bound"; CS:APP 3e §5.7.2

Q: In C compiled at `-O1`, CS:APP's `combine2` (length hoisted out of the loop) beats `combine1` (accessor call and length re-read every iteration) by a wide margin. In your C# port the two run at the same speed. What does the course say to conclude?
- That hoisting never matters in C#, because the CLR caches every property getter after its first call in the process
- That the benchmark is broken, since CS:APP's measured gap is a property of the algorithm and must appear on any runtime
- That the JIT probably inlined `Length` and `Get`, removing the overhead `combine2` attacks; read the listing to confirm
- That the C# port is memory-bound, since a managed array access always waits on a cache miss before the loop continues
<!-- YW5zOjI= -->
> Each CS:APP step attacks one limit, and the limit is a property of the code the compiler produced, not of the source. RyuJIT will likely inline small accessors, which already removes the call overhead `combine2` was meant to remove, so the gap can vanish (the deck's inlinable variant shows the calls gone; the field accumulator's memory chain stays). Even with real calls (`NoInlining`) the deck measured no gain from hoisting, 15.28 against 14.47 cycles per element, because the per-element `Get` call dominates. The course's rule is to check the listing before explaining a number. There is no getter cache, and a small array is not memory-bound.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence); Aula/class-04 deck, "The same loop with inlinable accessors (L04 Q8)", "combine2: code motion (CS:APP 5.4)", "Reading the measurement against the bounds"; CS:APP 3e §5.4

## formal-setup

Q: An operation has latency $L$ (cycles from inputs to result), issue time $I$ (minimum cycles between two independent starts on one unit) and capacity $C$ (number of such units). For a reduction with one such operation per element, which bounds are correct?
- With one chain, CPE $\ge L/C$, since all units share the chain; with independent work, CPE $\ge I$ on every unit
- With one chain, CPE $\ge L$, since each result waits for the last; with independent work, CPE $\ge I/C$ over all units
- With one chain, CPE $\ge L \cdot I$, since each start waits a full latency; with independent work, CPE $\ge 1/C$ only
- With one chain, CPE $\ge I$, since pipelined units hide latency; with independent work, CPE $\ge L/C$ over all units
<!-- YW5zOjE= -->
> A single accumulator makes every operation wait for the previous result, and only one unit can be working on that chain at a time, so CPE $\ge L$: extra units do not help. With enough independent operations each unit starts one every $I$ cycles and $C$ units run in parallel, so CPE $\ge I/C$. Pipelined units hide latency only when there is independent work to fill them.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds); Aula/class-04 deck, "Definition: operation characteristics (CS:APP 5.7.2)", "Proposition: the throughput bound"; CS:APP 3e §5.7.2

Q: Compare `sum += a[i]` over an `int[]` with `node = node.Next; sum += node.Value;` over a linked list. In the data-flow graph of each loop, which operations form the critical path?
- In both loops only the adds through `sum`, since the core can always issue loads ahead of the adds that use them
- In both loops the loads, since every load must wait for the previous one to leave the load unit before it starts
- For the array the index increment, since `i` feeds every load; for the list only the adds through `sum` are chained
- For the array the adds through `sum`; for the list also the `Next` load, whose address comes from the last load
<!-- YW5zOjM= -->
> In the array loop the addresses depend only on `i`, so loads are independent and run ahead, and the chain is the adds through the accumulator. In pointer chasing the next address is the result of the previous load, so load latency enters the loop-carried chain and sets the bound. The index increment is a chain too, but of 1-cycle adds, never the longest one.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Limiting factors); Aula/class-04 deck, "From a listing to its data-flow graph (CS:APP 5.7.3)"; CS:APP 3e §5.12

## conditions

Q: In `for (int i = 0; i < a.Length; i++) c[i] = a[i] + b[i];` over three `int[]` arrays, which accesses can the JIT prove in range from the loop alone?
- All three, because the JIT knows the three arrays are distinct objects and so they all share the same length
- Only `a[i]`, since the bound proves $i < a.\text{Length}$; `b[i]` and `c[i]` keep a check or need a cloned loop
- None of them, because the loop writes to `c`, and a write may change $c.\text{Length}$ during the loop body
- Only `a[i]` and `b[i]`, since reads are proven from any bound while writes like `c[i]` are always checked
<!-- YW5zOjE= -->
> The JIT removes a check only when it can prove $0 \le i < \text{length}$ for the array being indexed. The loop condition proves it for `a` and says nothing about `b` or `c`, so those keep a check, or the JIT clones the loop behind an up-front length test; confirm in the listing. Array lengths are immutable, and reads and writes are checked alike. Slicing to a common length first gives the JIT what it needs.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Bounds-check elimination in RyuJIT); Aula/class-04 deck, "When the check stays: options in order of preference"

Q: A $2\times2$ version of a sum loop keeps two accumulators (even and odd elements), adds a scalar tail loop, and returns their sum. Under which condition does it return the same result as the one-accumulator loop?
- Exactly for `long` data at every length $n$, because the tail loop covers odd $n$; for `double` only up to rounding
- Exactly for any element type, provided $n$ is even, since the two chains then see every element in the original order
- Exactly for `double` data at every length $n$, since IEEE addition is commutative and so the order makes no difference
- Never exactly, for any type, since the two partial sums are combined only once at the end of the loop body
<!-- YW5zOjA= -->
> Splitting a sum into partial sums is a reassociation. Integer addition (mod $2^{64}$ for `long`) is associative, so the result is exact, as long as the tail handles the last element when $n$ is odd. Floating-point addition is commutative but not associative, so the `double` result can differ in the last bits, which is why the lab asserts equality with a tolerance and why the JIT never makes this change itself.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence); Aula/class-04 deck, "combine6: $2\times2$ — two accumulators", "The numerical side of reassociation (L04 Q10)"; CS:APP 3e §5.9.1

## assumptions

Q: A student predicts a `double` product loop's throughput bound from CS:APP's table (FP multiply: latency 5, capacity 2) and finds the measured CPE far from it on a Zen 4 laptop. Which assumption of the prediction failed?
- That the loop was compiled at Tier1, since CS:APP's numbers hold only for fully optimised code on any processor
- That the product was computed in `float`, since CS:APP's $L$ and $C$ are for single precision and `double` costs twice
- That the measurement used two accumulators, since CS:APP's numbers already include the effect of the accumulators
- That the table describes the core measured: CS:APP used Haswell, so take $L$, $C$ from Fog's tables
<!-- YW5zOjM= -->
> The bounds are only as good as the $L$ and $C$ fed into them, and those are properties of one microarchitecture. CS:APP's Fig. 5.12 is its Haswell reference machine; a different core has different latencies and port counts, so the prediction must use Fog's instruction tables (or uops.info) for the CPU measured. The CS:APP numbers are for `double` and do not include accumulators.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds), Common pitfalls; Aula/class-04 deck, "The course machine: Coffee Lake (Skylake family)", "Pitfalls (2/3): numbers you cannot trust"; Fog, instruction_tables

Q: The throughput-bound analysis assumes the out-of-order core keeps many iterations of the loop in flight. Which assumption does that rest on, and what breaks when it is dropped?
- That the loop has no loads: a load stalls the in-order front end, so the core can never run ahead across iterations
- That the loop uses no more than four registers: with more, renaming is disabled and only true dependencies remain
- That the branches are predicted: a mispredict flushes the speculative iterations and adds a penalty per miss
- That the array is sorted: unsorted data reorders the micro-ops, so the reorder buffer retires them out of order
<!-- YW5zOjI= -->
> The core runs ahead by speculating past branches; the work done beyond a branch is kept only if the prediction was right. A predictable loop-closing branch keeps the pipeline full; a data-dependent, mispredicted branch flushes it and costs a penalty each time (Class 05). Loads are what the core runs ahead on, renaming does not switch off, and retirement is always in order.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Out-of-order superscalar cores; Limiting factors); Aula/class-04 deck, "A superscalar out-of-order core (CS:APP 5.7, simplified)"; H&P 6e ch 3

## formal-results

Q: A reduction uses an operation with latency $L$, issue time 1 and capacity $C$. With $k$ independent accumulators and no register spills, which statement of the resulting CPE is correct and complete?
- CPE $\approx \max(L/k,\,1/C)$: it falls as $L/k$ until $k$ reaches $C \cdot L$, and stays at $1/C$ for any larger $k$
- CPE $\approx L/k$ for every $k \ge 1$, so doubling the number of accumulators always halves the cycles per element
- CPE $\approx L/(k\,C)$ for every $k \ge 1$, since each accumulator gets its own set of $C$ units to work with
- CPE $\approx L - k$ until $k$ reaches $L$, and stays at one cycle per element for any number of accumulators past it
<!-- YW5zOjA= -->
> $k$ chains each advance once per $L$ cycles, giving $L/k$, but no number of chains beats the units' limit $1/C$; the crossover is $k = C\cdot L$. The hypothesis "no spills" matters: past the register file (16 `xmm` registers without AVX-512) extra accumulators live on the stack and add loads and stores, so CPE rises again. Halving forever ignores the throughput bound, and $L/(kC)$ double-counts the units.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds; Limiting factors); Aula/class-04 deck, "Theorem: how many accumulators", "Register limits: 16 accumulators fit, 20 spill"; CS:APP 3e §5.9.1

Q: In `for (...) dest += d[i];` the accumulator `dest` is a `ref double` that the JIT cannot prove free of aliasing with `d`. Which bound on the CPE is correct?
- CPE $\ge L_{\text{add}}$, since store-to-load forwarding makes the round trip through memory cost nothing extra
- CPE $\ge$ the DRAM load latency, since a value that was just stored must be read back from main memory each time
- CPE $\ge 1/C_{\text{add}}$, since the store and the next load go to different units and so run fully in parallel
- CPE $\ge L_{\text{add}}$ plus the store-to-load forwarding delay, as each add waits on the last store
<!-- YW5zOjM= -->
> Because `dest` may alias an element of `d`, the JIT must load, add and store `dest` every iteration. The loop-carried chain then runs through memory: the next load must get the value the previous store wrote, which forwarding delivers from the store buffer but not for free, so the chain is the add plus the forwarding delay. It never goes to DRAM, and it cannot overlap because each iteration needs the last one's value. Fix: accumulate in a local.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence; Limiting factors); Aula/class-04 deck, "combine3: why a ref accumulator is slow"; CS:APP 3e §5.12.2

## empirics

Q: You benchmark `combine1` through `combine7` on a `double[]` of 100 million elements, and every optimised version shows the same CPE. What is the most likely flaw in the experiment?
- The array is too small, so the fixed call overhead dominates and hides the differences between the seven versions
- BenchmarkDotNet averaged the versions together, since methods in one class share the same warm-up iterations
- The array is far larger than the caches, so the loop is bound by memory bandwidth and accumulators cannot show
- Tiered compilation kept every version at Tier0, since methods that run long loops are never promoted to Tier1
<!-- YW5zOjI= -->
> 800 MB streams from DRAM, and a streaming loop is bandwidth-bound: the core waits for data, so shortening the dependency chain changes nothing. The lab sizes the arrays to stay in L1/L2 so that the core, not memory, is measured. BenchmarkDotNet measures each method separately, and OSR and the Tier1 rejit move long-running loops to optimised code.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Limiting factors); Aula/class-04 deck, "Statistics and threats for CPE experiments", "Lab brief"

Q: On the course machine (.NET 10, i7-9750H) a $20\times20$ version of the `double` product loop (twenty accumulators) is slower than the $16\times16$ version. Which evidence in the `[DisassemblyDiagnoser]` listing confirms register spilling as the cause?
- A `call` inside the loop body, since a spilled accumulator is restored through a runtime helper on each iteration
- Loads and stores to stack slots such as `[rsp+...]` inside the loop body, reading and writing accumulator values
- A bounds-check `cmp`/`jae` pair per access, since spilling forces the JIT to re-check every index it had proven
- More `vmulsd` instructions per iteration than in the $16\times16$ version, since each spill duplicates a multiply
<!-- YW5zOjE= -->
> A spill keeps a value on the stack because there are not enough registers, so the loop gains memory traffic to stack slots: a load before each use and a store after each update, which also puts memory latency back into the chains. Twenty multiplies per iteration are expected for $20\times20$, not a symptom; and the $16\times16$ version, whose loads fold into `vmulsd`, has no stack traffic in its loop. Measured: CPE 1.21 at $16\times16$, 1.53 at $20\times20$. Spills involve no helper calls and do not affect bounds checks.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Limiting factors), Self-check questions; Aula/class-04 deck, "Register limits: 16 accumulators fit, 20 spill", "Measured: the combine family on the course machine"; CS:APP 3e §5.11.1
