---
quiz: "Class 07 — Data-Oriented Layout and Value Types: foundations"
tags:
  foundations: "Foundations: the useful-bytes view and data-oriented design"
  formal-setup: "The layout model: objects, structs, alignment"
  conditions: "When an in-place update or a boxing-free call holds"
  assumptions: "Assumptions behind struct layouts and what each buys"
  formal-results: "Stating the size rule and the useful-bytes result"
  empirics: "Measuring it: allocation, IL and the layout lab"
---

## foundations

Q: The course defines the useful-bytes ratio of a loop as the bytes it reads or writes per element divided by the bytes brought into cache per element. When does that ratio predict the ranking of two data layouts?
- Always, because run time is proportional to bytes fetched whether the loop is memory-bound or compute-bound
- Only when the data fits in L1, because outside L1 the prefetcher hides every bandwidth difference between layouts
- Only for struct layouts, because class objects are reached through references and so have no defined ratio at all
- When the loop is memory-bound, so time is about bytes fetched over bandwidth; with data in L1 the gap shrinks
<!-- YW5zOjM= -->
> The ratio is a prediction for memory-bound loops: speed is roughly bandwidth times the fraction of each fetched line that is used. A compute-bound loop, or one whose data already sits in L1, is limited by something else, so the gap between layouts narrows; the lab measures it rather than assuming it. Class objects have a ratio too (reference + header + MT pointer + fields fetched per element), and prefetching hides latency, not wasted bytes.
> Ref: rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA); Aula/class-07 deck, "Motivation 1: how much of each line do you use?", "Where the model breaks"; Fabian ch 1

Q: Data-oriented design (Fabian) is presented as the alternative to modelling a program around its domain objects. Which statement of its starting point is correct?
- Start from the transforms that run most and lay out data so each one streams through memory, not from the domain's nouns
- Start from the domain's entities, give each one a class, and then convert the hottest class to a struct with the same fields
- Start from the smallest footprint, so every type becomes a packed struct with `Pack = 1` and no padding left anywhere
- Start from SIMD: every collection becomes structure-of-arrays, since SoA beats AoS for every operation a program does
<!-- YW5zOjA= -->
> Data-oriented design asks what operations the program runs over its data and how often, then shapes the data for those access patterns: SoA where a loop touches few fields of many entities, AoS where it uses most fields of one, hot/cold splits, indices instead of references. Converting a class to a struct keeps the entity-first design; `Pack = 1` trades alignment for size and makes access slower; SoA everywhere makes whole-entity operations scatter.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Data-oriented design); Aula/class-07 deck, "Motivation 1: how much of each line do you use?", "Hot/cold splitting"; Fabian ch 1, ch 4

## formal-setup

Q: A class has instance fields totalling $F$ bytes ($F \ge 8$, a multiple of 8, no padding) and its objects are held in a `T[]` on 64-bit .NET. How many bytes of memory does each element account for?
- $F$ bytes, since the array stores every object's fields inline, the same way as a struct array of that element
- $F + 8$ bytes, since the only overhead per element is the 8-byte reference the array holds to the object
- $8 + 16 + F$ bytes: the 8-byte reference in the array, then an object with header, MethodTable pointer and fields
- $16 + F$ bytes, since one header and one MethodTable pointer in the array header are shared by all elements
<!-- YW5zOjI= -->
> An array of a class type stores references (8 bytes each); every object lives elsewhere with its own 8-byte header and 8-byte MethodTable pointer before the fields, so the element costs $24 + F$ bytes and a dependent load. The array's own header and MT pointer belong to the array object, not to its elements. For the deck's particle ($F = 32$) this is the 56 bytes per particle behind the 0.29 useful-bytes ratio.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Reference-type layout); Aula/class-07 deck, "Definition 2: a reference-type object on x64", "Definition 4: arrays on x64"; Kokosa 2e ch 4

Q: A struct `{byte A; long B; byte C;}` is declared with `[StructLayout(LayoutKind.Sequential, Pack = 1)]`. What does `Pack = 1` change in the layout model, and what does it cost?
- It reorders the fields largest first, so the struct reaches its minimum size without leaving any field misaligned
- It sets every field's alignment to 1: padding goes, the struct is 10 bytes, but the `long` sits at a misaligned offset
- It aligns the struct to one cache line, so no element of an array of this struct ever straddles two 64-byte lines
- It packs the whole struct into one register, so it is copied and passed with a single move instruction on x64
<!-- YW5zOjE= -->
> Under the default rule each field is aligned to its size, so the `long` would start at offset 8 and the struct take 24 bytes. `Pack = 1` caps alignment at 1 byte: fields go back to back (1 + 8 + 1 = 10 bytes), and the `long` at offset 1 needs misaligned loads. It exists for interop and wire formats, not to save memory in hot code. Reordering is `LayoutKind.Auto` or manual field order; padding to a line is `Size = 64`.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Field layout and alignment); Aula/class-07 deck, "[StructLayout] and friends"; CS:APP 3e §3.9.3

## conditions

Q: You update a `List<ParticleS>` in place through `Span<ParticleS> span = CollectionsMarshal.AsSpan(list)`, where `ParticleS` is a mutable struct. Under which condition do writes through `span` reach the list's elements?
- While no Add or Remove runs on the list: an Add may swap in a new backing array, and `span` keeps viewing the old one
- Only when `ParticleS` is a `readonly struct`, since writes through a span of a mutable struct land on element copies
- Only when the list was created with an exact capacity, since the span is a snapshot copy taken at that list size
- Always, since the span tracks the list object itself and follows it to any new backing array it allocates later
<!-- YW5zOjA= -->
> `AsSpan` returns a view of the list's current backing array, so `span[i].X += 1` writes the element itself, unlike the list indexer, which returns a copy. The view is valid only while the array is not replaced: growing the list allocates a new array, and later writes through the old span are lost (Remove shifts elements under it). A `readonly struct` cannot be written at all, and the span is a view, not a snapshot.
> Ref: rules/07_data-oriented-layout.md, Code patterns (Mutating a `List<struct>` in place); Aula/class-07 deck, "Copies: where a struct is held matters"; Kokosa 2e ch 13

Q: `static int Cmp<T>(T x, T y) where T : IComparable<T> => x.CompareTo(y);` is called with a struct type. What condition makes this call free of boxing?
- It holds only when the struct is `readonly`, since a mutable struct must be boxed before any interface method runs
- It holds for any interface-typed parameter, since `IComparable<int> x` as a parameter compiles to the same direct call
- It holds only once Tier1 compiles the method, since Tier0 code always boxes a value type before an interface call
- `T` is a generic parameter, so the JIT compiles a copy for that struct and emits a constrained, direct call
<!-- YW5zOjM= -->
> For value types the JIT specialises generic code per type, and the IL uses a constrained call, so `CompareTo` is called directly on the value and can be inlined, with no allocation. Declaring the parameter as the interface type instead converts the struct to that interface, which is a boxing allocation on every call. The guarantee does not depend on `readonly` or on the tier.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Avoiding boxing); Aula/class-07 deck, "Boxing: the hidden allocation"; Richter 4e ch 5

## assumptions

Q: Code relies on a C# struct with the default `LayoutKind.Sequential` keeping its declaration order in managed memory. When does that assumption fail, and what should you do?
- When the struct is stored in an array, since arrays reorder the fields of each element to pack them more tightly
- When the struct holds references: the runtime may reorder its managed fields, so measure with `Unsafe.SizeOf`
- When the struct is under 16 bytes, since small structs are always kept in registers and so have no field offsets
- When Tier1 recompiles the code that uses it, since Dynamic PGO may move hot fields to the front of the struct
<!-- YW5zOjE= -->
> The `Sequential` guarantee is about the unmanaged (marshalled) layout. For a struct containing references the runtime is free to lay out the managed fields its own way, so size and offsets must be measured, not assumed. Arrays store elements with the type's layout unchanged, and the JIT never changes a type's field layout at run time; registers matter only for locals, not for stored structs.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Field layout and alignment); Aula/class-07 deck, "[StructLayout] and friends"

Q: Replacing a `List<MyClass>` with a `MyStruct[]` is meant to remove pointer chasing from a hot loop. What assumption about `MyStruct` makes that work, and what breaks without it?
- That `MyStruct` is `readonly`; without it each element is boxed on the heap and the array holds references instead
- That `MyStruct` is under 16 bytes; above that, arrays store structs out of line and keep a pointer per element
- That its hot fields are data, not references; a struct holding an object reference brings the dependent load back
- That `MyStruct` implements `IEquatable<T>`; without it each read of an element boxes it to call `Equals` on it
<!-- YW5zOjI= -->
> A struct array stores the fields inline, so a stride-1 loop streams them with no extra load. That buys nothing if the fields the loop reads are themselves references: each one is again a dependent load to wherever its object lives. Struct arrays are contiguous whatever the struct's size or mutability; the 16-byte guideline is about copying cost, and `IEquatable<T>` matters for equality and hashing, not for reading elements.
> Ref: rules/07_data-oriented-layout.md, Common pitfalls; Aula/class-07 deck, "Definition 3: value types are stored inline", "Pitfalls 2: boxing and equality"; Fabian ch 8

## formal-results

Q: Entities of $s$ bytes each are stored either as a struct array (AoS) or as one array per field (SoA). A memory-bound loop over $n$ entities (large $n$) uses $u < s$ bytes of each. Which statement of the useful-bytes ratios is correct and complete?
- AoS has ratio $s/u$ and SoA has ratio $u/s$, so the layout with the larger ratio is the slower one when memory-bound
- AoS and SoA both have ratio $u/s$, since the loop reads the same fields and the total data size is the same in both
- AoS has ratio $u/s$ and SoA ratio $1$, if each used field has its own array; SoA wins by about $s/u$ when memory-bound
- AoS has ratio $1$ and SoA ratio $u/s$, since AoS keeps one entity in one line while SoA spreads it over several lines
<!-- YW5zOjI= -->
> In AoS a stride-1 walk brings in all $s$ bytes of each entity and uses $u$; in SoA the loop streams only the arrays it uses, so every fetched byte is used. When the loop is memory-bound, time scales with bytes fetched, so the predicted gain is about $s/u$ (the deck's particle: 16 of 32 bytes, ratio 0.5 against 1.0). The hypotheses matter: if the loop uses all fields ($u = s$) or is not memory-bound, the prediction vanishes.
> Ref: rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA); Aula/class-07 deck, "Definition 6: AoS, SoA and the traffic of a loop", "The model applied: particles with 8 fields"; Fabian ch 1, ch 8

Q: A struct with sequential layout and only primitive fields is laid out under the default alignment rules on x64. Which statement of its layout and size is correct and complete?
- Each field starts at a multiple of its own size, and the total is rounded up to a multiple of the largest field size
- Each field starts at a multiple of 8 bytes on x64, so the total size is always 8 times the number of declared fields
- Fields are placed back to back with no gaps, and the total is rounded up to a multiple of 8 bytes on 64-bit runtimes
- Each field starts at a multiple of its own size, and the total is just the end of the last field, with no tail padding
<!-- YW5zOjA= -->
> Two rules give the layout: alignment of each field to its size (padding before it if needed), and tail padding so the size is a multiple of the largest alignment, which keeps every element of an array aligned. That is why `{byte, long, byte}` is 24 bytes and `{long, byte, byte}` is 16. Without tail padding the second element of an array would put its `long` at a misaligned address.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Field layout and alignment); Aula/class-07 deck, "Definition 1: alignment, offset, size (CS:APP §3.9.3)", "Layout step by step: {byte A; long B; byte C}"; CS:APP 3e §3.9.3

## empirics

Q: You suspect that a hot path in your code boxes a struct on every call. Which evidence does the course accept as showing it?
- A higher Mean in BenchmarkDotNet, since boxing is the only reason a struct path can be slower than a class path
- `[MemoryDiagnoser]` reporting Allocated $> 0$ per operation, confirmed by `box` instructions in the method's IL
- The struct's `Unsafe.SizeOf<T>()` growing by 16 bytes, since a boxed struct carries a header and an MT pointer
- A rising cache-miss counter, since a boxed value is always fetched from DRAM rather than from the L1 data cache
<!-- YW5zOjE= -->
> Boxing is an allocation, so a struct path that should allocate nothing shows non-zero Allocated under `[MemoryDiagnoser]`; the `box` instruction in the IL shows where it happens. A slower Mean has many possible causes, `Unsafe.SizeOf<T>` reports the unboxed size whatever the call does, and a fresh box is usually in cache right after allocation.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Avoiding boxing); Aula/class-07 deck, "Boxing: the hidden allocation", "Worked example 5: answer (measured on .NET 10)"

Q: The lab compares particle updates over class-AoS, struct-AoS and SoA layouts. Which experimental design tests the layout claim fairly?
- Use a few hundred particles so every run is fast and stable, and report each layout's mean time as an absolute number
- Make the SoA loop touch all eight fields, so that every layout does exactly the same work per particle per frame
- Allocate the class objects in order once and keep that order, since shuffling them tests the GC rather than layout
- Size the data past the caches, report ratios against class-AoS with Allocated, and also shuffle the class objects
<!-- YW5zOjM= -->
> The useful-bytes prediction applies to memory-bound loops, so the data must not fit in L1; results are ratios to a baseline in one run, and Allocated must be 0 per frame. Shuffling the class objects' allocation order exposes the pointer chasing that in-order bump allocation hides. A loop that touches every field is the case where AoS is already optimal, so it tests nothing about SoA.
> Ref: rules/07_data-oriented-layout.md, Common pitfalls; Aula/class-07 deck, "Empirical side 1: a BenchmarkDotNet layout benchmark", "Empirical side 5: threats to a layout benchmark", "Lab brief"
