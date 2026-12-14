# Unit 04 - Pipelines, ILP and the code-optimization playbook

> **Class** - 04 (deck: Aula/class-04/class-04-pipelines-ilp.pdf; lab: Labs/lab-04-pipelines-ilp/)
> **Main book** - CS:APP 3e §4.4 (General Principles of Pipelining), §5.1-5.12 (Optimizing Program Performance: compiler limits through memory performance)
> **Other refs** - H&P 6e ch 3 (Instruction-Level Parallelism), App. C (Pipelining); Stallings 8e ch 12 (Processor Structure and Function), ch 14 (Instruction-Level Parallelism and Superscalar Processors); Fog MA §2 (Out-of-order execution) + the pipeline chapter of your core (e.g. §11 Skylake, §12 Ice/Tiger Lake, §13 Alder Lake, §22-24 Zen 1-4), Fog OC §12 (Out of order execution); Fog *instruction_tables* (version 2025-09-20, on disk: latency and reciprocal throughput per instruction and core); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 3 (CPU Microarchitecture), Ch. 9 (Optimizing Computations, §9.1 Data Dependencies); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 7 (CPU-Bound Benchmarks, section Instruction-Level Parallelism)
> **Model course** - CMU 15-213 L15 (Code Optimization); MIT 6.172 L2 (Bentley Rules for Optimizing Work)

---
## Learning goals

- Explain pipelining, hazards and out-of-order superscalar execution well enough to predict a loop's speed.
- Compute a loop's **latency bound** and **throughput bound** from instruction latencies and unit counts.
- Find the critical path (the loop-carried dependency chain) in C# code and in its disassembly.
- Apply the CS:APP playbook in C#: code motion, removing redundant memory references, unrolling, multiple accumulators, reassociation.
- Remove bounds checks with patterns the JIT recognizes, and know when `Unsafe`/`MemoryMarshal` is justified.
- Use the Bentley rules as a checklist for "reduce the work" before "do the work faster".

## Key concepts

**Pipelining** (CS:APP §4.4, H&P App. C). Split an instruction's work into $k$ stages separated by registers; in steady state one instruction completes per cycle even though each takes $k$ cycles. Throughput rises, latency rises slightly (register overhead), and the slowest stage sets the clock. **Hazards**: data (a value not yet produced: forwarding or a stall), control (the next PC unknown: prediction, unit 05), structural (one unit, two users).

**Out-of-order superscalar cores** (CS:APP §5.7, H&P ch 3, Fog MA §2). Front end: fetch, decode into micro-ops, branch prediction. **Register renaming** removes false (WAR/WAW) dependencies. Micro-ops wait in a scheduler until their operands are ready and dispatch to **execution ports** (several ALUs, load/store units, FP/vector units). The **reorder buffer (ROB)** retires them in program order. The machine therefore runs ahead across many iterations as long as only *true* data dependencies constrain it.

**Two bounds** (CS:APP §5.7.2). For each operation, the core has a *latency* $L$ (cycles from inputs to result) and an *issue time* / *capacity* $C$ (how many such units can start one per cycle).
- **Latency bound:** if every iteration depends on the previous result (a sequential chain such as `acc = acc * a[i]`), CPE $\ge L$.
- **Throughput bound:** with enough independent work, CPE $\ge 1/C$ per operation (also limited by loads: with two load units and one load per element, CPE $\ge 0.5$).
- To reach the throughput bound you need enough independent chains in flight: with $k$ accumulators, CPE $\approx L/k$ until $k \ge C \cdot L$ (CS:APP §5.9).

Take $L$ and $C$ for your core from Fog's *instruction_tables* (or uops.info); do not reuse textbook numbers for a different CPU.

**The CS:APP sequence** (`combine1`→`combine6`, §5.3-5.9), in C# terms:
1. **Code motion** (§5.4): hoist loop-invariant work (`list.Count`, a property getter that is not inlined, `Math.Sqrt(k)`) out of the loop.
2. **Reduce procedure calls** (§5.5): access the data directly (`Span<T>`) instead of through a per-element accessor with its own checks.
3. **Eliminate unneeded memory references** (§5.6): accumulate in a local, not in a field or `ref` parameter that the JIT must write back each iteration (aliasing: it cannot prove the store doesn't alias the input).
4. **Loop unrolling** (§5.8): fewer loop-overhead instructions per element; alone it does not break the dependency chain.
5. **Multiple accumulators** (§5.9.1): $k$ independent partial results, combined at the end.
6. **Reassociation** (§5.9.2): `acc = acc * (a[i] * a[i+1])` shortens the chain. For floating point this changes rounding, so no compiler does it for you.

**Limiting factors** (§5.11). Register spilling when $k$ is too large (x86-64 has 16 GPRs / 16 vector registers without AVX-512); branch mispredictions (unit 05). **Memory performance** (§5.12): load latency enters the chain in pointer chasing; a store followed by a load to the same address is forwarded but serializes.

**Bounds-check elimination in RyuJIT.** The JIT removes the check when it can prove `0 <= i < length`:
- `for (int i = 0; i < a.Length; i++) … a[i]` (array or span, same variable as the bound);
- `foreach` over an array or span;
- after an explicit `if ((uint)i >= (uint)a.Length)` guard, or after slicing a span to the exact length used.
When the shape does not fit (e.g. `a[i + 1]`, two arrays with one bound), check the disassembly; use `MemoryMarshal.GetReference` + `Unsafe.Add` only after proving the bound yourself, in a small, tested method.

**Bentley rules** (MIT L2): *data structures* (packing, encoding, augmentation, precomputation, caching, sparsity), *loops* (hoisting, sentinels, unrolling, fusion, eliminating wasted iterations), *logic* (constant folding, common-subexpression elimination, algebraic identities, short-circuiting, ordering tests, combining tests), *functions* (inlining, tail-recursion elimination, coarsening recursion). Apply them before micro-tuning.

## Common pitfalls

- Unrolling without multiple accumulators and expecting a large win: the critical path is unchanged.
- Too many accumulators: spills to the stack add loads and stores to every iteration.
- Assuming the JIT reassociates FP or vectorizes a scalar loop for you: RyuJIT does not auto-vectorize general loops (as of .NET 10; check Toub's .NET 11 post); do it by hand (unit 10).
- Accumulating into a field (`_sum += …`) or through a `ref` parameter: a store per iteration on the critical path.
- Taking latency/throughput numbers from a different microarchitecture than the one you measure on.
- Removing bounds checks with `Unsafe` in code that has no proof of the bound: memory corruption instead of an exception.
- Measuring a "faster" version that computes a different result: assert equality (with a tolerance for reassociated FP).

## Code patterns

`combine1`-style baseline vs. the optimized forms (product of `double[]`):

```csharp
// combine1-like: accessor call + property length each iteration, accumulate through a field
public double Combine1()
{
    _acc = 1.0;
    for (int i = 0; i < Length(); i++) _acc *= Get(i);
    return _acc;
}
[MethodImpl(MethodImplOptions.NoInlining)] int Length() => _data.Length;
[MethodImpl(MethodImplOptions.NoInlining)] double Get(int i) => _data[i];

// combine4-like: direct span access, local accumulator (latency bound: CPE ≈ L(fmul))
public double Combine4()
{
    ReadOnlySpan<double> d = _data;
    double acc = 1.0;
    for (int i = 0; i < d.Length; i++) acc *= d[i];
    return acc;
}

// 4x4: unroll by 4 with 4 independent accumulators (approaches the throughput bound)
public double Combine4x4()
{
    ReadOnlySpan<double> d = _data;
    double a0 = 1, a1 = 1, a2 = 1, a3 = 1;
    int i = 0;
    for (; i <= d.Length - 4; i += 4)
    {
        a0 *= d[i]; a1 *= d[i + 1]; a2 *= d[i + 2]; a3 *= d[i + 3];
    }
    for (; i < d.Length; i++) a0 *= d[i];         // tail
    return (a0 * a1) * (a2 * a3);
}
```

Reassociation (2x1a in CS:APP): one chain, half as long:

```csharp
for (; i <= d.Length - 2; i += 2) acc *= d[i] * d[i + 1];
```

Hoisting and slicing for bounds checks:

```csharp
static int SumFirst(ReadOnlySpan<int> s, int n)
{
    s = s[..n];                       // one check here...
    int sum = 0;
    for (int i = 0; i < s.Length; i++) sum += s[i];   // ...none in the loop
    return sum;
}
```

Predicting the bound (fill in $L$, $C$ from Fog's tables for your CPU):

```csharp
static double LatencyBoundCpe(double latency) => latency;
static double ThroughputBoundCpe(double unitsPerCycle) => 1.0 / unitsPerCycle;
static int AccumulatorsNeeded(double latency, double unitsPerCycle) => (int)Math.Ceiling(latency * unitsPerCycle);
```

## Self-check questions

1. Define latency bound and throughput bound, and give the CPE each predicts for a `double` multiply on your CPU.
2. Why does unrolling `combine4` by 2 with a single accumulator barely change its CPE for `double` multiply?
3. With $L = 4$ and $C = 2$, how many accumulators are needed to reach the throughput bound, and what happens with 16?
4. Why can't the JIT keep `_acc` in a register in `Combine1`, even if `Get` were inlined?
5. Which kinds of floating-point code may give different results after reassociation, and how do you test them?
6. List three loop shapes where RyuJIT removes the bounds check and one where it does not.
7. Pick three Bentley rules and give a C# example of each.
8. What evidence in the disassembly shows that a 4x4 version is spilling registers?
