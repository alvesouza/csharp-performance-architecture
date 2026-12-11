---
quiz: "Class 04 — Pipelines, ILP and the Optimisation Playbook: concepts"
tags:
  pipeline-ooo: "Pipelining, hazards and out-of-order execution"
  bounds-chains: "Latency and throughput bounds, accumulators and reassociation"
  bce: "Bounds-check elimination and the playbook"
---

## pipeline-ooo

Q: Compared with an unpipelined design, what does splitting instruction execution into $k$ pipeline stages improve in steady state?
- Each instruction's latency shrinks by a factor k, since every stage does only a fraction of it
- The clock is set by the fastest stage, so splitting the work always raises the frequency
- Throughput rises to about one completion per cycle, though each instruction still takes k cycles
- Data hazards disappear, since each instruction sits in a different stage from its neighbours
<!-- YW5zOjI= -->
> Pipelining overlaps instructions: once the pipeline is full, one completes per cycle, but each still passes through all $k$ stages, so latency stays the same or grows slightly (pipeline register overhead). The slowest stage, not the fastest, sets the clock, and data hazards remain — they are handled by forwarding or stalls.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Pipelining); CS:APP 3e §4.4

Q: What does register renaming remove in an out-of-order core?
- False dependencies, where two instructions only reuse a register name, not a value
- True data dependencies, where one instruction needs a value another one produces
- Control hazards, where the next fetch address depends on an unresolved branch
- Structural hazards, where two instructions need the single divider in one cycle
<!-- YW5zOjA= -->
> Renaming maps architectural registers onto many physical ones, so WAR and WAW conflicts — a register name reused for an unrelated value — vanish. True (read-after-write) dependencies remain; they are what limits the machine. Control hazards are handled by branch prediction, not renaming.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Out-of-order superscalar cores); CS:APP 3e §5.7

## bounds-chains

Q: In the loop `acc = acc * a[i]` over a `double[]`, every multiply needs the product from the iteration before it. What bounds its cycles per element?
- The throughput bound, one over the number of multiply units, since loads run ahead freely
- The latency bound, the multiply latency L, since each product waits for the one before it
- The loop overhead of increment, compare and branch, since the multiplies overlap fully
- The bounds check on a[i], since its compare-and-branch sits on the loop's critical path
<!-- YW5zOjE= -->
> With one loop-carried chain, each multiply cannot start until the previous result exists, so CPE $\ge L$. The loads are independent and run ahead, but the multiplies cannot overlap: the throughput bound is only reachable with several independent chains.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds); CS:APP 3e §5.7

Q: A `double` product loop is unrolled by two but keeps a single accumulator. Why does its cycles per element barely change?
- The JIT rolls the loop back up, since it never keeps hand-unrolled floating-point code
- Unrolling doubles the bounds checks, and their cost cancels out the saved loop overhead
- The two multiplies compete for one multiply unit, so they never issue in the same cycle
- There are still n dependent multiplies on one chain, so the latency bound is unchanged
<!-- YW5zOjM= -->
> Unrolling removes loop overhead (increment, compare, branch) per element, but it does not break the dependency chain: every multiply still waits for the previous one. It helps only when overhead, not latency, dominates; to move the latency bound you need multiple accumulators or reassociation.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence) and Common pitfalls; CS:APP 3e §5.8

Q: An operation has latency $L$ cycles and capacity $C$ (how many units can each start one per cycle). Why does reaching its throughput bound need about $C \cdot L$ independent accumulators?
- Each accumulator needs its own execution unit, so the count must equal the number of units
- Each accumulator removes one cycle of loop overhead, and the overhead is L cycles per element
- Every unit must have enough independent operations in flight to cover its latency each cycle
- The reorder buffer retires one chain per cycle, so L chains keep it busy and C keeps it full
<!-- YW5zOjI= -->
> Each unit is pipelined: it can start a new operation every cycle, but the result arrives $L$ cycles later. To keep all $C$ units busy, $C \cdot L$ independent operations must be in flight; with $k$ accumulators, CPE $\approx L/k$ until $k \ge C\cdot L$. Accumulators share pipelined units — they do not each need a unit of their own.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Two bounds); CS:APP 3e §5.9

Q: Why can adding too many accumulators make a loop slower instead of faster?
- The reorder buffer can track only four chains at once and stalls the front end beyond that
- They exceed the available registers, so spills add loads and stores to every iteration
- Each extra accumulator lengthens the critical path by one latency of the combining step
- The JIT inserts one bounds check per accumulator, and the extra checks dominate the body
<!-- YW5zOjE= -->
> x86-64 has 16 general-purpose and 16 vector registers without AVX-512. Past that, accumulators are spilled to the stack, adding memory traffic to each iteration. The final combine happens once after the loop, so it does not lengthen the per-iteration chain.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Limiting factors) and Common pitfalls; CS:APP 3e §5.11

Q: Why will RyuJIT never rewrite a single-accumulator `double` sum into the reassociated form `acc = acc + (a[i] + a[i+1])`, although the same change on `long` values would be exact?
- Double addition is not associative, so reordering changes the rounding; long addition is exact
- The JIT cannot prove a[i+1] is in range, so it keeps one bounds check per element for doubles
- Double additions run on the vector unit, which has only one adder and cannot overlap them
- Reassociation needs an extra register, and doubles already use all sixteen xmm registers
<!-- YW5zOjA= -->
> Compilers preserve program semantics. For floating point, $(a+b)+c \neq a+(b+c)$ in general, so reassociation changes the result's last bits and is your decision, not the JIT's. Integer addition modulo $2^{64}$ is associative, so the transformation is exact there.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence) and Common pitfalls; CS:APP 3e §5.9

Q: A loop accumulates into a field or through a `ref` parameter instead of a local. Why must the JIT keep a load and a store in every iteration?
- Fields are always volatile in C#, so every write must reach main memory before the next read
- The JIT keeps all ref parameters in memory, since registers cannot hold managed pointers
- Writes to a field trigger a GC write barrier, which reloads the value from memory each time
- The destination may alias an element being read, so the JIT cannot keep it in a register
<!-- YW5zOjM= -->
> If the destination could be one of the input elements (`Combine3(arr, ref arr[^1])`), each store may change what a later load reads, so both must stay — and store-to-load forwarding puts memory latency on the chain. Accumulating in a local and writing once removes it. Ordinary fields are not volatile.
> Ref: rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence); CS:APP 3e §5.6

## bce

Q: Which loop shape lets RyuJIT remove the bounds check on `a[i]`?
- A for loop with i < a.Length, using the same array as the loop bound and the indexed access
- A for loop with i < n, where n is a separate int parameter passed in by the caller
- A for loop with i < a.Length whose body also reads a[i + 1] for a pairwise operation
- A for loop with i < b.Length, where b is a second array assumed to be as long as a
<!-- YW5zOjA= -->
> The JIT removes the check when it can prove `0 <= i < length`: the loop bound is the indexed array's own `Length`. A separate `n`, a second array's length or an access at `i + 1` break that proof and may keep one check per access; slicing a span to `n` first restores it.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Bounds-check elimination in RyuJIT); CS:APP 3e §5.4

Q: A loop is latency-bound on a floating-point dependency chain, and a colleague proposes removing its bounds checks with `Unsafe.Add`. What outcome does the course predict?
- A large win, since every bounds check is a mispredicted branch on the critical path
- A crash, since Unsafe.Add cannot be used on managed arrays without pinning them first
- Little change to CPE, since the checks are off the chain; fix the dependency chain first
- A slowdown, since removing the checks disables the JIT's loop unrolling for that method
<!-- YW5zOjI= -->
> A bounds check is a compare and a never-taken branch: it adds micro-ops but is not on the loop-carried chain, so a latency-bound loop barely notices it. Shorten the chain first; `Unsafe` is a measured last resort, and only with a proven bound. The branch is predicted correctly, so it is not a misprediction.
> Ref: rules/04_pipelines-ilp.md, Key concepts (Bounds-check elimination in RyuJIT) and Common pitfalls; CS:APP 3e §5.11
