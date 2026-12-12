---
quiz: "Class 09 — Garbage Collector Internals and Tuning: foundations"
tags:
  foundations: "Foundations: tracing, survivors and what a GC costs"
  formal-setup: "The GC model: generations and the phases of a collection"
  conditions: "When an ephemeral GC is correct and when compaction pays"
  assumptions: "Assumptions behind generations and GC APIs, and what each buys"
  formal-results: "Stating the no-GC region and write-barrier guarantees"
  empirics: "Measuring it: counters, traces, GCStats and fair comparisons"
---

## foundations

Q: The .NET GC is a tracing collector. In this model, what counts as garbage, and what does the work of one collection mainly scale with?
- Objects whose reference count dropped to zero; the work scales with the reference stores made since the last GC
- Objects not reachable from any root; the work follows what survives, which is marked and copied, not the garbage
- Objects older than gen2's age threshold; the work scales with the total bytes allocated since the process started
- Objects unused for one GC interval; the work scales with the amount of garbage, since each dead object is freed
<!-- YW5zOjE= -->
> Garbage is whatever cannot be reached from the roots (thread stacks and registers, statics, GC handles, the finalization queue); cycles are no problem because there is no reference counting. The collector touches live objects (marks them, copies them when compacting) and never visits dead ones individually, so a gen0 GC full of garbage is cheap. Age and "recent use" do not define liveness; reachability does.
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Aula/class-09 deck, "Tracing GC: garbage is what you cannot reach"; Kokosa 2e ch 7; CS:APP 3e §9.10

Q: A service runs many gen0 GCs, each of them short. The course's model separates what sets GC frequency from what sets pause time. Which lever does it point to here?
- Shrink the live heap, since the number of gen0 GCs is set by how much data survives each collection
- Turn on background GC, since gen0 collections then run concurrently with threads and stop pausing them
- Cut the allocation rate, since GC frequency follows bytes allocated per second while pauses follow survivors
- Call `GC.Collect()` between requests, since an induced full GC resets the budget and delays the next gen0 GC
<!-- YW5zOjI= -->
> A gen0 GC is triggered when the allocation budget is used up, so frequency follows the allocation rate; the pause length follows what survives and must be marked and copied. Many short GCs therefore call for fewer bytes allocated (Class 08 tools), not a smaller live heap. Background GC applies to gen2 only (gen0/1 GCs stay blocking), and `GC.Collect()` adds a full blocking GC and promotes live objects.
> Ref: rules/09_gc-internals.md, Key concepts (Generational hypothesis; Flavours); Aula/class-09 deck, "Blocking vs background collections"; Kokosa 2e ch 7

## formal-setup

Q: In the .NET generational model, which generations does a collection of generation $k$ ($k \in \{0, 1, 2\}$) condemn, and where do the objects that survive it go?
- Generations $0$ to $k$; survivors move up one generation (gen2 ones stay), and a gen2 GC, LOH included, is a full GC
- Generation $k$ alone; survivors move straight to gen2, and the LOH is collected by every gen0 GC as large objects die
- Generations $k$ to $2$; survivors stay where they are, since only a compaction ever promotes objects to the next one
- Generation $k$ alone; survivors stay in generation $k$ until they survive $k + 1$ GCs, then move up one generation
<!-- YW5zOjA= -->
> A GC of generation $k$ also collects every younger generation, survivors are promoted one generation, and gen2 is the full GC; the LOH is logically gen2 and collected only then. This is what makes young collections cheap: they condemn a small, mostly dead part of the heap. Collecting older generations with a young GC would defeat the scheme, and the LOH is never part of an ephemeral GC.
> Ref: rules/09_gc-internals.md, Key concepts (Generational hypothesis; Heap layout); Aula/class-09 deck, "The generational hypothesis"; Kokosa 2e ch 7

Q: A .NET collection runs in phases while managed threads are suspended. Which description of the phases, in order, is correct?
- Sweep frees every object without a mark bit first, then mark sets bits on survivors, then compact moves them all
- Mark from the roots, then compact every time, since sweeping is used only for the LOH and never for gen0 or gen1
- Plan picks objects to free by their age, mark then checks their reference counts, and sweep zeroes their memory
- Mark from the roots, plan groups live objects into plugs and estimates compaction's gain, then sweep or compact
<!-- YW5zOjM= -->
> Mark sets a bit on every reachable object of the condemned generations; plan groups live objects into plugs separated by gaps and computes where plugs would move; then the GC either sweeps (gaps become free-list space, nothing moves) or compacts (plugs slide together and every reference is updated). Sweeping needs marks first, the choice is made per collection rather than fixed, and no phase uses reference counts.
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Aula/class-09 deck, "Anatomy of a collection"; Kokosa 2e ch 8-10

## conditions

Q: An ephemeral (gen0) GC marks from the roots without scanning gen2. Under which condition does it still find every live gen0 object?
- Only if no gen2 object references a gen0 object, which the C# compiler enforces by rejecting such stores in code
- If every old-to-young reference is found another way: the write barrier marks cards, and those objects act as roots
- Only if a background gen2 GC runs at the same time, since its marking reports every old-to-young reference found
- Always, since a gen0 object reachable only from gen2 is garbage by definition and may be freed without a check
<!-- YW5zOjE= -->
> A gen0 object may be live only because an old object points at it. To find such references without scanning gen2, the JIT emits a write barrier on reference stores into heap objects, which marks the card covering the destination; the gen0 GC treats objects under marked cards as extra roots. Without that, live young objects would be freed. Old-to-young references are legal and common (caches, lists).
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Aula/class-09 deck, "Card table and write barrier: old $\to$ young references"; Kokosa 2e ch 8

Q: After the mark phase, the GC can either sweep or compact the condemned generations. Under which condition does compacting pay off?
- Always for gen0 and never for gen2, since only the youngest generation can have its references updated in place
- Whenever some object is pinned, since pinned objects must be moved out of the way before allocation can resume
- Only when the heap is under 85,000 bytes, since larger heaps can only be compacted through the LOH setting
- When the plan phase finds gaps large enough that reclaiming them is worth copying plugs and fixing references
<!-- YW5zOjM= -->
> Compaction removes fragmentation and restores bump allocation and locality, but it copies every live plug and updates every reference to it; sweeping only turns gaps into free-list space. The plan phase estimates the gain and decides. Gen2 can be compacted too (a blocking compacting gen2 GC); pinned objects block compaction around them rather than forcing it; 85,000 bytes is the LOH object threshold, not a heap size.
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Aula/class-09 deck, "Anatomy of a collection"; Kokosa 2e ch 9-10

## assumptions

Q: `GC.AllocateUninitializedArray<T>(n)` lets the runtime skip zeroing a new array. What assumption must the calling code satisfy, and what follows if it does not?
- That the array is under 85,000 bytes; a larger one is placed on the LOH, where the call throws at run time
- That `T` is a reference type; for value types the call always zeroes, so it only helps arrays of objects
- That each element is written before being read; else reads see stale bytes, and small arrays are zeroed anyway
- That the array is pinned; an unpinned uninitialized array gets zeroed again by the next compaction that moves it
<!-- YW5zOjI= -->
> Skipping the zero-fill saves work only for large arrays the code overwrites completely; the API is a hint, and small arrays are still zeroed. Reading an element first returns whatever bytes were there. The reverse of the second option holds: arrays of references are always zeroed, because the GC must never see a garbage pointer. The call is meant for large arrays, which do go to the LOH.
> Ref: rules/09_gc-internals.md, Key concepts (Tuning knobs); Aula/class-09 deck, "Allocation APIs that help the GC"

Q: Generational collection rests on the hypothesis that most objects die young. What does this assumption buy, and what happens when a workload breaks it?
- Gen0 GCs scan a small, mostly dead area and are cheap; objects that live just long enough reach gen2 and die there
- Gen0 GCs need no roots, since stacks cannot hold young objects; if it fails, the thread stacks must be scanned too
- Gen2 never needs collecting, since old objects never die; if it fails, the heap grows until the process is killed
- The write barrier can be skipped for young objects; if it fails, every reference store has to run the barrier again
<!-- YW5zOjA= -->
> Because most of gen0 is dead at collection time, a young GC marks and copies little and frees a lot. Objects that survive gen0 and gen1 and then die (time-based caches, buffers held across long awaits, big batches) are copied twice and then need an expensive gen2 GC: the mid-life crisis. Roots, gen2 collections and the write barrier are needed whether or not the hypothesis holds.
> Ref: rules/09_gc-internals.md, Key concepts (Generational hypothesis; Mid-life crisis); Aula/class-09 deck, "The mid-life crisis"; Kokosa 2e ch 12

## formal-results

Q: A call `GC.TryStartNoGCRegion(totalSize)` returns `true`. Which statement of what that guarantees is correct and complete?
- No GC runs while the process allocates at most `totalSize` bytes; beyond it a GC may run and end the region
- No GC runs until `EndNoGCRegion` is called, however much is allocated, since the heap just grows meanwhile
- No gen0 GC runs within `totalSize`, but background gen2 GCs carry on, since those never pause any thread
- No GC runs on the calling thread within `totalSize`; allocations on other threads can still trigger a GC
<!-- YW5zOjA= -->
> The runtime reserves enough memory up front for `totalSize` bytes of allocation, so nothing in that budget triggers a collection. Exceeding it allows a GC, which ends the region; that is why the course checks `GCSettings.LatencyMode == GCLatencyMode.NoGCRegion` before calling `EndNoGCRegion`. The budget covers the process, not one thread, and it is not an unbounded licence to allocate.
> Ref: rules/09_gc-internals.md, Key concepts (Tuning knobs), Code patterns; Aula/class-09 deck, "Latency controls (use sparingly)"; Kokosa 2e ch 15

Q: The JIT inserts a write barrier for the generational GC. Which statement of which stores run that barrier is correct and complete?
- Every store to memory, locals and value-type fields included, since the GC must see every write the program makes
- Only stores into gen2 objects, since the JIT knows each object's generation when it compiles the store instruction
- Only stores made while a background GC runs, since the card table is needed only during concurrent marking work
- Stores of a reference into a heap object; stores to locals, or of non-reference values, run no barrier at all
<!-- YW5zOjM= -->
> Only a reference written into the heap can create an old-to-young pointer the next ephemeral GC must find, so only those stores run the barrier helper (which marks the card when needed). Locals are reported as roots directly, and an `int` field cannot point anywhere. The JIT cannot know an object's generation at compile time, so the check happens at run time, and the cards are used by every ephemeral GC, not only during background GC.
> Ref: rules/09_gc-internals.md, Key concepts (Phases); Aula/class-09 deck, "Card table and write barrier: old $\to$ young references"; Kokosa 2e ch 8

## empirics

Q: The course splits GC diagnosis into "is the GC a problem?" and "which allocation causes it?". Which pairing of question and tool matches its method?
- `dotnet-counters` finds which allocation site causes the gen2 GCs, and PerfView GCStats shows only the heap size
- `dotnet-counters` shows if the GC is a problem (% time in GC, GC counts); a gc-verbose trace in GCStats shows why
- `[MemoryDiagnoser]` run in production gives pause percentiles per request; a trace is needed for Debug builds only
- `GC.CollectionCount(2)` read once at shutdown answers both, since the gen2 count is the whole cost of the GC
<!-- YW5zOjE= -->
> Counters are cheap and live: allocation rate, GC counts per generation, % time in GC, heap size. They tell you whether to look further. For causes you need a trace (`dotnet-trace collect --profile gc-verbose`) read in PerfView's GCStats: every GC's generation, reason, pause and promoted bytes, plus allocation stacks. `[MemoryDiagnoser]` is a benchmark tool, and one counter at shutdown gives neither rate nor cause.
> Ref: rules/09_gc-internals.md, Key concepts (Measuring); Aula/class-09 deck, "Observing the GC from outside: the tool chain"

Q: You compare Workstation, Server and DATAS GC on a GC-heavy service. Which measurement protocol gives a valid comparison between the three?
- Run each flavour under the debugger in a Debug build, so every GC can be inspected as it happens in each run
- Report one GC count per flavour, from runs of different lengths, and pick the flavour with the fewest gen2 GCs
- Same workload and duration, Release, no debugger: report throughput, peak working set, % GC, pause percentiles
- Report the average pause time only, since the mean pause sums up the latency of each flavour in one number
<!-- YW5zOjI= -->
> The flavours trade memory for throughput, so both throughput and peak working set must be reported, from runs with identical workload and duration (rates, not single counts), with CPU and core count recorded. A Debug build or a debugger extends object lifetimes and distorts the GC. Pauses are reported as percentiles, because the tail is what users see and an average hides it.
> Ref: rules/09_gc-internals.md, Key concepts (Measuring), Common pitfalls; Aula/class-09 deck, "Lab brief"; Aula/class-09 deck, "GC flavours: Workstation, Server, DATAS"
