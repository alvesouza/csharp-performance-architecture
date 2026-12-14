# Unit 05 - Branch prediction and control flow

> **Class** - 05 (deck: Aula/class-05/class-05-branch-prediction.pdf; lab: Labs/lab-05-branch-prediction/)
> **Main book** - CS:APP 3e §3.6 (Control, incl. conditional moves), §5.11 (Some Limiting Factors: branch prediction and misprediction penalties); Fog MA §3 (Branch prediction)
> **Other refs** - H&P 6e ch 3 (dynamic branch prediction); Stallings 8e ch 14 (Instruction-Level Parallelism and Superscalar Processors); Watson 2e ch 5 (General Coding and Class Design: exceptions, interface dispatch); Richter 4e ch 20 (Exceptions and State Management); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 10 (Optimizing Branch Prediction); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 7 (CPU-Bound Benchmarks, section Branch Prediction); BenchmarkDotNet hardware counters <https://benchmarkdotnet.org/articles/configs/diagnosers.html> **[not fetched]**
> **Model course** - CMU 15-213 L3-4 (Machine Programming: control); Cornell CS 3410 wk 6 (RISC-V control flow)

---
## Learning goals

- Explain how a pipelined core speculates past branches and what a misprediction costs.
- Estimate the expected cost of a branch from its misprediction rate and the penalty for your core.
- Rewrite data-dependent branches as branch-free code (masks, `Math.Min/Max`, conditional moves, lookup tables), and check that the JIT emitted `cmov`/`csel`.
- Recognize when *sorting or partitioning the data* is the better fix.
- Keep exceptions and other cold paths off the hot path.
- Measure mispredictions with BenchmarkDotNet hardware counters or `perf stat`.

## Key concepts

**Why prediction exists** (CS:APP §5.11.2, Fog MA §3). The front end must fetch the next instruction long before a branch's condition is computed. The core *speculates*: it follows the predicted path and executes it; if the guess was wrong, the speculative work is discarded and the pipeline restarts from the correct target. Fog MA §3: "The number of wasted clock cycles is approximately equal to the length of the pipeline." His measurements: 15-20 cycles on Intel Haswell, Broadwell, Skylake and the later "Lake" cores (§3.8); about 18 on AMD Zen 1-3 and 15-18 on Zen 4 (§3.13). Use the subsection for your core.

**Predictors** (H&P ch 3, Fog MA §3). Two-bit saturating counters per branch; global history combined with the address (gshare-like); modern cores use large multi-table predictors that learn long patterns (Fog MA §3.8: several tables of local and global history on recent Intel cores; §3.13: perceptron-based prediction on Zen). A **branch target buffer (BTB)** predicts targets of taken and indirect branches; a **return stack buffer** predicts `ret`. Loop branches and branches with regular patterns are predicted almost perfectly; branches on random data are not.

**Expected cost.** For a branch executed $n$ times with misprediction rate $p$ and penalty $P$ cycles:
$$\text{extra cycles} \approx n \cdot p \cdot P.$$
A random 50/50 condition gives $p \approx 0.5$, so each element pays about $P/2$ cycles - far more than the work in a simple loop body. A sorted input makes $p \approx 0$ (one switch point).

**Conditional moves** (CS:APP §3.6.6). `cmov` (x86) / `csel` (Arm64) compute both values and select one with no control dependency: no prediction, no penalty, but both sides always execute and the select becomes part of the data dependency chain. Good when both sides are cheap and side-effect free and the branch is unpredictable; bad when the branch is predictable (it adds work) or one side is expensive. RyuJIT performs *if-conversion* for simple patterns (a ternary or `if` assigning one local) and emits `cmov`/`csel`; confirm in the disassembly, since loops and complex conditions may stay as branches.

**Branch-free formulations** (C#):
- `Math.Min`, `Math.Max`, `Math.Clamp` on integers usually compile to compare + `cmov`.
- Comparison → mask: `-(int)(x >= t)` is not legal C#, but `(x - t) >> 31` gives $0$/$-1$ when no overflow is possible, and `b ? 1 : 0` becomes `setcc`.
- Lookup tables replace a chain of `if`s; `switch` on dense integers becomes a jump table (an *indirect* branch, predicted by the BTB from history).
- Partition first, then process each class without a branch (or sort, when it is cheap relative to the work).

**Exceptions** (Richter ch 20, Watson ch 5). Throwing is very expensive (stack trace capture, two-pass unwinding through the runtime); catching is free when nothing throws. Use exceptions for exceptional cases; use `TryParse`/`TryGetValue`/`TryAdd` patterns where failure is common. Keep `throw` statements in separate `[DoesNotReturn]` helper methods so the hot method stays small and inlinable, and the JIT lays the cold path out of line.

**Block layout and PGO.** C# has no `likely` annotation; the JIT uses heuristics (a `throw` block is cold) and, with Dynamic PGO, measured edge counts to put the hot path on the fall-through side.

**Measuring.** `[HardwareCounters(HardwareCounter.BranchMispredictions, HardwareCounter.BranchInstructions)]` adds per-operation counts (Windows ETW; run elevated). On Linux: `perf stat -e branches,branch-misses dotnet <app>`.

## Common pitfalls

- Expecting a branch-free rewrite to help a predictable branch: it often makes things slower.
- Assuming the JIT left a branch (or emitted `cmov`) without reading the disassembly; .NET versions differ.
- Benchmarking with data that is accidentally sorted or periodic (a `Random` with a short pattern, or the same small array reused) so the predictor learns it.
- Turning a branch into a `cmov` that lengthens a loop-carried dependency chain (unit 04): it can lose against a well-predicted branch.
- Using exceptions for control flow (parsing user input with `int.Parse` in a `try`).
- Hiding a branch inside a lambda or virtual call: the indirect call has its own target prediction cost.
- Sorting to save branches when the sort costs more than the mispredictions it removes ($O(n \log n)$ vs. $O(n)$).

## Code patterns

The lab's three variants ("sum elements $\ge 128$" over `byte[]`):

```csharp
public long Branchy()
{
    long sum = 0;
    foreach (byte b in _data)
        if (b >= 128) sum += b;              // unpredictable on random data
    return sum;
}

public long BranchFree()
{
    long sum = 0;
    foreach (byte b in _data)
    {
        int mask = (127 - b) >> 31;          // -1 if b >= 128, else 0 (b in 0..255: no overflow)
        sum += b & mask;
    }
    return sum;
}

public long Ternary()
{
    long sum = 0;
    foreach (byte b in _data) sum += b >= 128 ? b : 0;  // may become cmov: check the disassembly
    return sum;
}
```

Benchmark with counters and a sorted/random switch:

```csharp
[MemoryDiagnoser, DisassemblyDiagnoser(maxDepth: 1)]
[HardwareCounters(HardwareCounter.BranchMispredictions, HardwareCounter.BranchInstructions)]
public class BranchBenchmarks
{
    [Params(false, true)] public bool Sorted;
    private byte[] _data = [];

    [GlobalSetup]
    public void Setup()
    {
        _data = new byte[1 << 20];
        new Random(42).NextBytes(_data);
        if (Sorted) Array.Sort(_data);
    }
    // [Benchmark(Baseline = true)] Branchy, [Benchmark] BranchFree, Ternary ...
}
```

Try-pattern instead of exceptions, and a throw helper:

```csharp
if (!int.TryParse(span, out int v)) { errors++; continue; }

static int Checked(int x)
{
    if (x < 0) ThrowNegative(x);
    return x * 2;
}
[DoesNotReturn] static void ThrowNegative(int x) => throw new ArgumentOutOfRangeException(nameof(x), x, null);
```

## Self-check questions

1. Using Fog's measured penalty for your core, estimate the extra time per element of the branchy loop on random data.
2. Why does sorting the array make the branchy version as fast as the branch-free one?
3. When does a `cmov` make a loop *slower* than a branch?
4. How do you verify that `b >= 128 ? b : 0` was if-converted by the JIT?
5. Why must the mask trick be checked for overflow, and why is it safe for `byte` inputs here?
6. A `switch` with 50 dense cases runs on random input. What kind of branch does it compile to, and how is that predicted?
7. Why is a `try`/`catch` block nearly free while a `throw` is expensive?
8. Which BDN attribute and which Linux command report branch mispredictions, and what privileges do they need?
