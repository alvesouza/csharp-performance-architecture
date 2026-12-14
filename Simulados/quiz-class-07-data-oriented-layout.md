---
quiz: "Class 07 — Data-Oriented Layout, Structs and Boxing: concepts"
tags:
  foundations: "Foundations: the layout rule and the traffic model"
  objects-structs: "Object headers, structs and layout"
  copies-boxing: "Copies, defensive copies and boxing"
  dod: "AoS vs. SoA and data-oriented design"
---

## foundations

Q: A struct's fields have sizes $s_i$ and power-of-two alignments $a_i$, each $s_i$ a multiple of $a_i$; let $A = \max_i a_i$. If the fields are stored in non-increasing order of alignment, what is the struct's size?
- $\sum_j s_j$ exactly, since sorting removes the internal and the trailing padding together for any set of fields
- $k \cdot A$ for $k$ fields, since after sorting each field occupies one slot of the largest alignment in the record
- $\lceil \sum_j s_j / A \rceil A$, the minimum over all orders: no internal gaps, only trailing padding below $A$
- $\sum_j \lceil s_j / A \rceil A$, since every field is padded up to the alignment of the record once it is sorted
<!-- YW5zOjI= -->
> By induction each field ends on a multiple of its own alignment, and $a_i \mid a_{i-1}$ for powers of two, so the next field starts with no gap. Every order must store $\sum_j s_j$ bytes and round up to a multiple of $A$, so the sorted order is minimal. `{byte a; long b; byte c; int d}` is 24 bytes as declared and 16 sorted (measured with `Unsafe.SizeOf` on .NET 10). Classes get this for free (auto layout puts references first, then by size); structs need the fields written largest first or `LayoutKind.Auto`.
> Ref: Aula/class-07 deck, "Definition 1: alignment, offset, size (CS:APP §3.9.3)", "Proposition 1: the sorting theorem", "Proof of Proposition 1", "Corollary: what padding can and cannot save"; rules/07_data-oriented-layout.md, Key concepts (Field layout and alignment); CS:APP 3e §3.9.3

Q: A loop streams once over $n$ entities, far more than the last-level cache holds, uses fields of total size $\sum_{j\in U} s_j$ per entity, and is limited by memory bandwidth $W$. With padded struct size $S$, what does the traffic model predict for $T_{\text{SoA}}/T_{\text{AoS}}$, and how did the measurement compare?
- $\sum_{j\in U} s_j / S$, since $W$ cancels; the ranking matched, with smaller gaps (not purely bandwidth-bound)
- $S / \sum_{j\in U} s_j$, since SoA moves more bytes; SoA measured slower than AoS, by about the predicted factor
- $|U|/k$, the fields used over the fields declared, since $W$ cancels; the runs measured exactly that ratio each time
- $1$, since both layouts read the same useful bytes per entity; the two measured equal within the benchmark's error
<!-- YW5zOjA= -->
> Under the hypotheses every byte of every touched line crosses the bus once, so time $\approx$ bytes$/W$: AoS moves $nS$, SoA only $n\sum_{j\in U}s_j$, and $W$ cancels in the ratio. On the i7-9750H (6 fields: struct 24 B, object 40 B): struct AoS 0.56 against 0.50 predicted, SoA 0.44 against 0.33, relative to the class array. The ranking held; the gaps were smaller because the loops are not purely bandwidth-bound. The model ranks layouts; measurement decides.
> Ref: Aula/class-07 deck, "Definition 6: AoS, SoA and the traffic of a loop", "Proposition 2: a traffic model for streaming loops", "Where the model breaks", "Empirical side 3: results on this machine"; rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA)

## objects-structs

Q: On 64-bit .NET, what does every heap object carry in addition to its own fields?
- Only a length field and a type code, packed into 8 bytes before the first declared field
- A copy of its declaring assembly's version, which the GC uses to check type compatibility
- A pointer back to the stack frame that allocated it, so the GC can find its owning thread
- An 8-byte object header and an 8-byte method-table pointer, so at least 24 bytes in total
<!-- YW5zOjM= -->
> Every object pays 16 bytes of overhead: the header (hash code, thin-lock bits, sync-block index) just before the method-table pointer that the reference points at; size $= \max(24, 8\lceil(16+F)/8\rceil)$. Measured on .NET 10: `new object()` 24 B, a 4-`float` class 32 B. A length field is added only for arrays.
> Ref: Aula/class-07 deck, "Definition 2: a reference-type object on x64", "Object and array sizes: one formula, checked"; rules/07_data-oriented-layout.md, Key concepts (Reference-type layout); Kokosa 2e ch 4

## copies-boxing

Q: A large struct is passed as an `in` parameter, and the callee calls one of the struct's methods. When does the compiler make a hidden defensive copy?
- Whenever the struct is larger than 16 bytes, whatever its declaration says about mutability
- When neither the struct nor the method is readonly, since the call could mutate the value
- Only when the method is virtual, since a virtual call needs a boxed copy of its receiver
- Only in Debug builds, since the Release JIT always passes in parameters by reference
<!-- YW5zOjE= -->
> `in` passes a read-only reference; if the member might mutate the struct, it is called on a copy. In the .NET 10 listing with a non-inlined member, 24 bytes were copied to the stack and the copy's address passed; with a `readonly struct` the caller's reference went straight through. When the member was small enough to inline, the JIT removed the copy — do not rely on it. Fix: `readonly struct` or `readonly` members.
> Ref: Aula/class-07 deck, "Defensive copies: in and non-readonly members", "Defensive copy in the machine code"; rules/07_data-oriented-layout.md, Key concepts (Struct design rules); Wagner 2e items 3-5

Q: Which of these operations boxes an `int` value?
- Assigning it to a variable of type object or of a non-generic interface such as IComparable
- Passing it to a generic method constrained with where T : struct, IComparable<T> instead
- Storing it in an int[] array, since each array element must become a separate heap object
- Passing it by ref to a method, since a ref parameter needs the value's address on the heap
<!-- YW5zOjA= -->
> Converting a value type to `object` or a non-generic interface allocates a box (header + MT + value): 24 B measured per `object o = 5`. A constrained generic call is compiled per value type: `int.CompareTo` was inlined completely, no call and no allocation. When measuring, store the result in a static: since .NET 10 the JIT can stack-allocate a box that does not escape.
> Ref: Aula/class-07 deck, "Definition 5: boxing and unboxing", "Boxing in the machine code", "Worked example 5: answer (measured on .NET 10)"; rules/07_data-oriented-layout.md, Key concepts (Avoiding boxing); Kokosa 2e ch 4

Q: A custom struct used as a `Dictionary` key, without implementing `IEquatable<T>`, makes lookups slow. Why?
- The dictionary must copy its whole table on each lookup, since struct keys cannot be hashed
- Struct keys are stored as references, so each lookup chases a pointer to the key's object
- The JIT refuses to inline any lookup that uses a struct key, so every call goes indirect
- The default ValueType.Equals and GetHashCode can use reflection and boxing on each lookup
<!-- YW5zOjM= -->
> Without `IEquatable<T>`, equality falls back to `ValueType.Equals`/`GetHashCode`, which box and may use reflection on every lookup. Measured on .NET 10: `KeyPlain` allocated 72 B per lookup, a `readonly record struct` key 0 B. Implement `IEquatable<T>` or let the compiler generate it with `record struct`.
> Ref: Aula/class-07 deck, "Equality, hashing and record struct", "Pitfalls 2: boxing and equality"; rules/07_data-oriented-layout.md, Key concepts (Struct design rules); Wagner 2e items 3-5

Q: With `arr` a `struct[]`, the code runs `var p = arr[i]; p.X = 1;`. What happens to the array?
- The element is updated, since a struct local holds a reference to its source element
- Nothing: only the local copy changes, and the element keeps its old value of X
- The compiler rejects it, since a struct read from an array is always read-only
- The element is boxed and updated on the heap, then copied back when p goes out of scope
<!-- YW5zOjE= -->
> Assignment copies all fields, so the update is silently lost (observed: the element still reads 0). Modify in place with a `ref` local (`ref var p = ref arr[i];`), `ref` iteration over a span, or `CollectionsMarshal.AsSpan` for a `List<T>` — without adding or removing while the span is held. It is `list[i].X = 1` that fails to compile (CS1612), not this code.
> Ref: Aula/class-07 deck, "Copies: where a struct is held matters", "Pitfalls 1: copies"; rules/07_data-oriented-layout.md, Key concepts (Value types); Kokosa 2e ch 13

## dod

Q: When is an array-of-structures (AoS) layout the better choice over structure-of-arrays?
- When a hot loop reads one or two fields across millions of entities in a single pass
- When the data will go through SIMD, since vector loads need each entity's fields together
- When entities have many fields of different types, since SoA needs one type per array
- When each access touches all fields of one entity, such as random lookups by an id
<!-- YW5zOjM= -->
> AoS keeps an entity's fields together, so an operation that uses most fields of one entity reads one place; SoA wins for few fields of many entities, and it is the layout SIMD wants. Measuring SoA with a loop that touches every field is a listed pitfall: AoS was already optimal for that pattern. Lay out for the hot loops only.
> Ref: Aula/class-07 deck, "AoS vs. SoA", "Pitfalls 3: layout decisions"; rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA); Fabian ch 1, ch 4, ch 8

Q: Data-oriented design's existential processing replaces a `bool IsAlive` field tested in every iteration. With what, and what does it save?
- Separate arrays for live and dead items, which removes the branch and the dead bytes
- A spare bit of another field for the flag, so the test costs no extra memory at all
- A sort of the array by the flag once per frame, so the branch becomes predictable
- An int index instead of the bool, so the GC no longer has to trace the flag's storage
<!-- YW5zOjA= -->
> Existence becomes membership: keep the entities that *are* alive (or burning) in their own array, so the loop runs over exactly the work, branch-free, and state changes become moves between arrays. Packing or sorting by the flag keeps the test; `int` indices are a different idea (handles instead of references, half the bytes of a reference and never traced by the GC).
> Ref: Aula/class-07 deck, "Existential processing (Fabian ch. 3)", "Component-based objects and ECS (Fabian ch. 4)"; rules/07_data-oriented-layout.md, Key concepts (Data-oriented design); Fabian ch 3

Q: In the deck's benchmark, `ClassAoSShuffled` updates the same `ParticleC` objects as `ClassAoS`, only through an array in shuffled order, and took 3.73 times as long. Why?
- Shuffling forces each object to be copied to a new heap address, so the loop now allocates on every pass
- The shuffled array holds more references, so the loop reads twice as many bytes of pointers per element
- Objects allocated in order sit contiguously and stream; in shuffled order each element is a dependent miss
- The shuffle makes the JIT fall back to Tier0 code, since the profile of the array no longer matches it
<!-- YW5zOjI= -->
> Both versions allocate 0 B per frame and load the same objects; only the address order changes. In allocation order the objects are contiguous and the prefetcher streams them; shuffled, every element's reference leads to an unpredictable address, so the loop becomes latency-bound pointer chasing and the bandwidth model underestimates it. Hence the threat to validity: real programs interleave allocations, so measure the shuffled case too.
> Ref: Aula/class-07 deck, "Reading the two listings side by side", "Empirical side 3: results on this machine", "Empirical side 5: threats to a layout benchmark"; rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA)
