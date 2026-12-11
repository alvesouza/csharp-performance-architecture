---
quiz: "Class 07 — Data-Oriented Layout and Value Types: concepts"
tags:
  objects-structs: "Object layout, value types and alignment"
  copies-boxing: "Copies, boxing and struct design"
  dod: "AoS vs. SoA and data-oriented design"
---

## objects-structs

Q: On 64-bit .NET, what does every heap object carry in addition to its own fields?
- Only a length field and a type code, packed into 8 bytes before the first declared field
- A copy of its declaring assembly's version, which the GC uses to check type compatibility
- A pointer back to the stack frame that allocated it, so the GC can find its owning thread
- An 8-byte object header and an 8-byte method-table pointer, so at least 24 bytes in total
<!-- YW5zOjM= -->
> Every object pays 16 bytes of overhead: the header (hash code, lock state) at a negative offset and the method-table pointer that the reference points at; the minimum object size is 24 bytes. A length field is added only for arrays.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Reference-type layout); Kokosa 2e ch 4

Q: Where is a value of a `struct` type stored?
- Inline where it is declared: in a local, a field of its container, or an array element
- Always on the stack, since value types are never allowed to live inside the managed heap
- On the heap in its own object, with the variable holding a reference to that object
- In a separate pool owned by the runtime, from which arrays copy elements on demand
<!-- YW5zOjA= -->
> A struct has no header and no method-table pointer; it lives wherever it is declared, so a struct field of a class is on the heap inside that object, and a `struct[]` stores its elements contiguously. "Structs live on the stack" is the common oversimplification; a separate heap object appears only when a struct is boxed.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Value types); Kokosa 2e ch 4

Q: With sequential layout, a struct with fields `{byte, long, byte}` occupies 24 bytes, but `{long, byte, byte}` occupies 16. Why does the field order change the size?
- The runtime stores bytes in pairs, so two adjacent byte fields share a single 8-byte slot
- The long must come first in any struct, otherwise the JIT adds a header to the value
- Each field is aligned to its size, so a byte placed before a long forces 7 bytes of padding
- Sequential layout rounds every field to 8 bytes, but the last two fields are merged into one
<!-- YW5zOjI= -->
> Each primitive is aligned to its own size, and the struct's size is a multiple of its largest field's alignment. In `{byte, long, byte}` the `long` needs 7 bytes of padding before it and the trailing `byte` needs 7 after; in `{long, byte, byte}` the two bytes sit together and only 6 bytes of tail padding remain. Order fields largest first.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Field layout and alignment); CS:APP 3e §3.9

## copies-boxing

Q: A large struct is passed as an `in` parameter, and the callee calls one of the struct's methods. When does the compiler make a hidden defensive copy?
- Whenever the struct is larger than 16 bytes, whatever its declaration says about mutability
- When neither the struct nor the method is readonly, since the call could mutate the value
- Only when the method is virtual, since a virtual call needs a boxed copy of its receiver
- Only in Debug builds, since the Release JIT always passes in parameters by reference
<!-- YW5zOjE= -->
> `in` passes a read-only reference. If the member might mutate the struct, the compiler calls it on a copy to protect the original — one copy per call. Declaring the struct `readonly`, or the member `readonly`, removes the copy. Size alone does not trigger it.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Struct design rules); Wagner 2e items 3-5

Q: Which of these operations boxes an `int` value?
- Assigning it to a variable of type object or of a non-generic interface such as IComparable
- Passing it to a generic method constrained with where T : struct, IComparable<T> instead
- Storing it in an int[] array, since each array element must become a separate heap object
- Passing it by ref to a method, since a ref parameter needs the value's address on the heap
<!-- YW5zOjA= -->
> Converting a value type to `object` or to a non-generic interface allocates a heap object (header + method-table pointer + a copy). A generic constraint makes the JIT emit a constrained, direct call with no allocation — the standard way to avoid boxing. `int[]` stores the values inline.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Value types and Avoiding boxing); Kokosa 2e ch 4

Q: A custom struct used as a `Dictionary` key, without implementing `IEquatable<T>`, makes lookups slow. Why?
- The dictionary must copy its whole table on each lookup, since struct keys cannot be hashed
- Struct keys are stored as references, so each lookup chases a pointer to the key's object
- The JIT refuses to inline any lookup that uses a struct key, so every call goes indirect
- The default ValueType.Equals and GetHashCode can use reflection and boxing on each lookup
<!-- YW5zOjM= -->
> Without `IEquatable<T>`, equality falls back to `ValueType.Equals`/`GetHashCode`, which can box and use reflection (when the struct has references or padding) — on every lookup. Implement `IEquatable<T>` or use a `record struct`, which implements it for you.
> Ref: rules/07_data-oriented-layout.md, Key concepts (Struct design rules) and Common pitfalls; Wagner 2e items 3-5

Q: With `arr` a `struct[]`, the code runs `var p = arr[i]; p.X = 1;`. What happens to the array?
- The element is updated, since a struct local holds a reference to its source element
- Nothing: only the local copy changes, and the element keeps its old value of X
- The compiler rejects it, since a struct read from an array is always read-only
- The element is boxed and updated on the heap, then copied back when p goes out of scope
<!-- YW5zOjE= -->
> Assignment copies all fields of a struct, so `p` is an independent copy and the update is silently lost. To modify in place, use a `ref` local (`ref var p = ref arr[i];`), `ref` iteration over a span, or `CollectionsMarshal.AsSpan` for a `List<T>`. It is `list[i].X = 1` that fails to compile, not this code.
> Ref: rules/07_data-oriented-layout.md, Common pitfalls and Key concepts (Value types); Kokosa 2e ch 13

## dod

Q: A hot loop reads only `X` and `Vx` of a million particles that each have 8 `float` fields. Why does a structure-of-arrays layout beat an array of structs here?
- SoA lets the JIT skip the bounds checks entirely, which AoS loops can never get removed
- SoA stores fewer bytes per particle in total, since it drops the padding between fields
- AoS brings every field of each particle in with the line, so most bytes moved are unused
- AoS needs one heap allocation per particle, so the GC dominates the time of the update
<!-- YW5zOjI= -->
> Caches move whole lines. With AoS the loop fetches all 8 fields to use 2, about four times the bytes it needs; SoA streams only the two arrays it reads, stride 1. A struct array is one allocation, not one per particle — that cost belongs to the class version.
> Ref: rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA); Fabian ch 1, ch 4, ch 8

Q: When is an array-of-structures (AoS) layout the better choice over structure-of-arrays?
- When a hot loop reads one or two fields across millions of entities in a single pass
- When the data will go through SIMD, since vector loads need each entity's fields together
- When entities have many fields of different types, since SoA needs one type per array
- When each access touches all fields of one entity, such as random lookups by an id
<!-- YW5zOjM= -->
> AoS keeps an entity's fields together, so an operation that uses most fields of one entity reads one place. SoA wins for few fields of many entities, and it is the layout SIMD needs — the opposite of the second option.
> Ref: rules/07_data-oriented-layout.md, Key concepts (AoS vs. SoA); Fabian ch 1, ch 4, ch 8

Q: Data-oriented design's existential processing replaces a `bool IsAlive` field tested in every iteration. With what, and what does it save?
- Separate arrays for live and dead items, which removes the branch and the dead bytes
- A spare bit of another field for the flag, so the test costs no extra memory at all
- A sort of the array by the flag once per frame, so the branch becomes predictable
- An int index instead of the bool, so the GC no longer has to trace the flag's storage
<!-- YW5zOjA= -->
> An item's existence is expressed by which array it is in, so the hot loop processes only live items: no per-item branch and no bytes spent on dead entries. Packing or sorting by the flag keeps the test; `int` indices are a different idea (handles instead of references).
> Ref: rules/07_data-oriented-layout.md, Key concepts (Data-oriented design); Fabian ch 3
