---
quiz: "Class 04 — Pipelines, ILP and the Optimisation Playbook: concepts"
tags:
  foundations: "Foundations: the latency bound and the accumulator theorem"
  pipeline-ooo: "Pipelining, hazards and out-of-order execution"
  bounds-chains: "Chains, accumulators, registers and reassociation"
  bce: "Bounds-check elimination and the playbook"
---

## foundations

Q: A loop extends a chain of true (read-after-write) dependences by $m$ operations of latency $L$ per element. Which lower bound on its CPE holds, and what can move it?
- CPE $\ge L/m$, and adding functional units of that kind lowers it, since the $m$ operations can then start together
- CPE $\ge mL$ whatever the units, ROB size or clock; only changing the chain (accumulators, reassociation) moves it
- CPE $\ge m/C$, where $C$ counts units of that kind, so a wider core with more units lowers it in direct proportion
- CPE $\ge mL$ only on in-order cores; an out-of-order core overlaps the chained operations and runs below the bound
<!-- YW5zOjE= -->
> The chain over $n$ elements has $nm$ operations, each unable to start before its predecessor's result exists, so $T(n) \ge nmL$ and CPE $\ge mL$. Out-of-order execution overlaps *independent* work; it cannot overlap a true dependence. Horner's `PolyH` puts a multiply and an add on the chain: bound $\approx 3.65 + 3.41 \approx 7.1$, measured 7.67 on the course machine, slower than the version with more multiplies.
> Ref: Aula/class-04 deck, "Proposition: the latency bound", "Worked example 5: the same experiment on Coffee Lake"; rules/04_pipelines-ilp.md, Key concepts (Two bounds); CS:APP 3e §5.7.2

Q: A reduction with an associative operation of latency $L$ and capacity $C$ (units that can each start one operation per cycle) is split into $k$ independent accumulators. Which bound holds, and from which $k$ is the throughput bound reached?
- CPE $\ge L\,k/C$, so more accumulators lengthen the chain and the best choice is a single accumulator
- CPE $\ge L/(k\,C)$, so each extra accumulator keeps lowering the bound, with no floor set by the units
- CPE $\ge \max(L, 1/C)$, so accumulators help only by removing loop overhead, which is reached at $k = C$
- CPE $\ge \max(L/k, 1/C)$, and the throughput bound is reached once $k \ge L\,C$ operations are in flight
<!-- YW5zOjM= -->
> Each accumulator carries a chain over $n/k$ elements, so CPE $\ge L/k$; the units still perform $n$ operations, so CPE $\ge 1/C$. They meet at $k = LC$: Little's law, operations in flight $=$ throughput $\times$ latency. CS:APP's Haswell: FP add $L=3, C=1 \Rightarrow k \ge 3$; FP multiply $L=5, C=2 \Rightarrow k \ge 10$. The i7-9750H has two FP ports, so $C = 2$ for add as well. The upper limit is the register file.
> Ref: Aula/class-04 deck, "Theorem: how many accumulators", "The course machine: Coffee Lake (Skylake family)"; rules/04_pipelines-ilp.md, Key concepts (Two bounds); CS:APP 3e §5.9.1

## pipeline-ooo

Q: Compared with an unpipelined design, what does splitting instruction execution into $k$ pipeline stages improve in steady state?
- Each instruction's latency shrinks by a factor k, since every stage does only a fraction of it
- The clock is set by the fastest stage, so splitting the work always raises the frequency
- Throughput rises to about one completion per cycle, though each instruction still takes k cycles
- Data hazards disappear, since each instruction sits in a different stage from its neighbours
<!-- YW5zOjI= -->
> Pipelining overlaps instructions: once the pipeline is full, one completes per cycle, but each still passes through all $k$ stages, so latency stays the same or grows (pipeline-register overhead). The slowest stage sets the clock, and the register overhead gives diminishing returns as $k$ grows. Data hazards remain and are handled by forwarding or stalls.
> Ref: Aula/class-04 deck, "Proposition: throughput and latency of a pipeline", "Corollary: the two limits of pipelining"; rules/04_pipelines-ilp.md, Key concepts (Pipelining); CS:APP 3e §4.4

Q: What does register renaming remove in an out-of-order core?
- False dependencies, where two instructions only reuse a register name, not a value
- True data dependencies, where one instruction needs a value another one produces
- Control hazards, where the next fetch address depends on an unresolved branch
- Structural hazards, where two instructions need the single divider in one cycle
<!-- YW5zOjA= -->
> The rename stage maps each write of an architectural register to a fresh physical register, so WAR and WAW conflicts vanish and reusing `xmm1` for unrelated values costs nothing. Reusing `xmm0` *as an accumulator* is a true (RAW) dependence and stays: that is what limits the machine. Control hazards are handled by branch prediction and the reorder buffer.
> Ref: Aula/class-04 deck, "Register renaming removes name dependences", "The reorder buffer and in-order retirement"; rules/04_pipelines-ilp.md, Key concepts (Out-of-order superscalar cores); Fog, microarchitecture ch 11

## bounds-chains

Q: A `double` product loop is unrolled by two but keeps a single accumulator (CS:APP's `combine5`, $2\times1$). Why does its cycles per element barely change?
- The JIT rolls the loop back up, since it never keeps hand-unrolled floating-point code
- Unrolling doubles the bounds checks, and their cost cancels out the saved loop overhead
- The two multiplies compete for one multiply unit, so they never issue in the same cycle
- There are still n dependent multiplies on one chain, so the latency bound is unchanged
<!-- YW5zOjM= -->
> Unrolling removes loop overhead per element but does not break the chain: every multiply still waits for the previous one. Measured on the i7-9750H: `combine4` 3.65, $2\times1$ 3.73 cycles per element. Two accumulators ($2\times2$) or reassociation ($2\times1a$) both give 1.94, exactly half.
> Ref: Aula/class-04 deck, "combine5: $2\times1$ unrolling", "Reading the measurement against the bounds", "Pitfalls (1/3): transformations that do not do what you think"; rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence); CS:APP 3e §5.8

Q: On .NET 10 and the course's i7-9750H, a `double` product loop was compiled with 16 and with 20 accumulators. What did the deck observe?
- Both spilled, since x86-64 without AVX-512 has 16 vector registers and the loads need registers too
- 16 fit (loads folded into `vmulsd`'s memory operand), 20 spilled to the stack, and 20 ran slower than 16
- Neither spilled (extra accumulators went to general-purpose registers once the xmm registers ran out)
- 16 spilled and 20 did not, because the JIT splits a larger unroll into two loops over halves of the array
<!-- YW5zOjE= -->
> With 16 accumulators each load folds into the multiply's memory operand, so `xmm0`–`xmm15` hold exactly the accumulators; the visible cost is ten `vmovaps` saves and restores of the callee-saved `xmm6`–`xmm15` in the prologue (Windows ABI). With 20, some accumulators live in stack slots: a store and a reload per spilled chain per iteration. Measured CPE: 1.21 at 16, 1.53 at 20. Beyond $L\cdot C$ there was nothing to gain anyway.
> Ref: Aula/class-04 deck, "Register limits: 16 accumulators fit, 20 spill", "Worked example 9 (L04 Q7): how many accumulators?"; rules/04_pipelines-ilp.md, Key concepts (Limiting factors); CS:APP 3e §5.11.1

Q: Why will RyuJIT never rewrite a single-accumulator `double` sum into the reassociated form `acc = acc + (a[i] + a[i+1])`, although the same change on `long` values would be exact?
- Double addition is not associative, so reordering changes the rounding; long addition is exact
- The JIT cannot prove a[i+1] is in range, so it keeps one bounds check per element for doubles
- Double additions run on the vector unit, which has only one adder and cannot overlap them
- Reassociation needs an extra register, and doubles already use all sixteen xmm registers
<!-- YW5zOjA= -->
> The JIT preserves semantics, and $(a+b)+c \neq a+(b+c)$ in floating point: summing $\{10^{16}, 1, -10^{16}, 1\}$ left to right gives 1, with two accumulators 2 (observed). So reassociation is your decision, and tests compare such results with a relative tolerance ($|r - r_{\text{ref}}| \le \varepsilon\,|r_{\text{ref}}|$); wrapping integer arithmetic is associative, so `int` versions are compared with `==`.
> Ref: Aula/class-04 deck, "combine7: $2\times1a$ — reassociation", "The numerical side of reassociation (L04 Q10)"; rules/04_pipelines-ilp.md, Common pitfalls; CS:APP 3e §5.9.2

Q: A loop accumulates into a field or through a `ref` parameter instead of a local (CS:APP's `combine3`). Why must the JIT keep a load and a store in every iteration?
- Fields are always volatile in C#, so every write must reach main memory before the next read
- The JIT keeps all ref parameters in memory, since registers cannot hold managed pointers
- Writes to a field trigger a GC write barrier, which reloads the value from memory each time
- The destination may alias an element being read, so the JIT cannot keep it in a register
<!-- YW5zOjM= -->
> If the destination could be one of the inputs (`Combine3(arr, ref arr[^1])`), each store may change what a later load reads, so both must stay, and the store-to-load forwarding latency joins the chain. Measured: `combine3` 8.84 cycles per element against 3.65 for `combine4`, which accumulates in a local and writes once. Ordinary fields are not volatile, and a `double` store needs no write barrier.
> Ref: Aula/class-04 deck, "combine3: why a ref accumulator is slow", "combine4: the latency-bound baseline", "Measured: the combine family on the course machine"; rules/04_pipelines-ilp.md, Key concepts (The CS:APP sequence); CS:APP 3e §5.6

## bce

Q: On .NET 10 (optimised code), which of these loops still keeps a per-element bounds check on its hot path?
- `for (i = 0; i < n; i++) s += a[i];` with `n` a parameter, since nothing relates `n` to `a.Length`
- `for (i = 0; i < a.Length - 1; i++) s += a[i + 1];`, since `i + 1` is not the loop variable itself
- `for (i = 0; i < idx.Length; i++) s += a[idx[i]];`, since the index is data and no invariant proves it
- `for (i = a.Length - 1; i >= 0; i--) s += a[i];`, since the JIT proves bounds only for upward loops
<!-- YW5zOjI= -->
> The JIT removes a check when it proves $0 \le i < $ `Length` from facts about the same array or span (`i < a.Length - 1` proves `i + 1` in range). When the proof needs a fact about another value (`n`, a second array, a reversed bound), .NET 10 clones the loop: one up-front guard selects a check-free copy. Only a data-dependent index like `a[idx[i]]` leaves no loop-invariant fact, so its check stays. Older runtimes and Tier0 differ: read your listing.
> Ref: Aula/class-04 deck, "Bounds-check elimination (BCE): the rule", "Worked example 4: answer and interpretation"; rules/04_pipelines-ilp.md, Key concepts (Bounds-check elimination in RyuJIT)

Q: A loop is latency-bound on a floating-point dependency chain, and a colleague proposes removing its bounds checks with `Unsafe.Add`. What outcome does the course predict?
- A large win, since every bounds check is a mispredicted branch on the critical path
- A crash, since Unsafe.Add cannot be used on managed arrays without pinning them first
- Little change to CPE, since the checks are off the chain; fix the dependency chain first
- A slowdown, since removing the checks disables the JIT's loop unrolling for that method
<!-- YW5zOjI= -->
> A bounds check is a compare and a never-taken branch: it adds micro-ops but is not on the loop-carried chain, so a latency-bound loop barely notices it. The deck's order of preference: slice so the loop uses the span's own `Length`, hoist a guard that implies the bound, and only as a measured, reviewed last resort `MemoryMarshal.GetArrayDataReference` with `Unsafe.Add` — where a wrong index is memory corruption.
> Ref: Aula/class-04 deck, "When the check stays: options in order of preference", "Pitfalls (1/3): transformations that do not do what you think"; rules/04_pipelines-ilp.md, Common pitfalls; CS:APP 3e §5.11
