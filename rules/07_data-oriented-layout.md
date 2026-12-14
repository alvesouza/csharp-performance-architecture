# Unit 07 - Data-oriented layout and value types

> **Class** - 07 (deck: Aula/class-07/class-07-data-oriented-layout.pdf; lab: Labs/lab-07-data-oriented-layout/)
> **Main book** - Fabian, *Data-Oriented Design* ch 1 (Data-Oriented Design), ch 4 (Component Based Objects), ch 8 (Optimisations), ch 9 (Helping the compiler); Kokosa 2e ch 4 (.NET Fundamentals), ch 13 (Miscellaneous Topics)
> **Other refs** - Richter 4e ch 5 (Primitive, Reference, and Value Types); Wagner 2e items 3-5 (Prefer Immutability for Value Types; Distinguish Between Value Types and Reference Types; Ensure That 0 Is a Valid State for Value Types); Hejlsberg 4e ch 11 (Structs); Alls ch 3 (Predefined Data Types and Memory Allocations); CS:APP 3e §3.9 (Heterogeneous Data Structures: alignment); Watson 2e ch 5 (General Coding and Class Design); Fabian ch 15 (Hardware); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 8 (§8.1 Cache-Friendly Data Structures); Akinshin, *Pro .NET Benchmarking* (2019) Ch. 8 (Memory-Bound Benchmarks, section Memory Layout: struct alignment); `InlineArray` docs <https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/proposals/csharp-12.0/inline-arrays> **[not fetched]**
> **Model course** - no dedicated lecture in the backbone courses; CS:APP §3.9 (alignment) as covered in CMU 15-213 L3-6

---
## Learning goals

- Draw the memory layout of a .NET object, a boxed value, an array of classes and an array of structs on 64-bit.
- Predict field offsets, padding and size for a struct, and control them with `[StructLayout]`.
- Choose between `class`, `struct`, `readonly struct`, `record struct` and `ref struct` from the access pattern, not from habit.
- Eliminate boxing and defensive copies on hot paths (`in`, `ref readonly`, generic constraints, `IEquatable<T>`).
- Restructure array-of-structures (AoS) into structure-of-arrays (SoA) when a hot loop touches a few fields of many entities.
- Explain data-oriented design: design around the data's access pattern, not around object identity.

## Key concepts

**Reference-type layout** (Kokosa ch 4). A heap object on 64-bit is: an 8-byte **object header** (sync-block index / hash code / thin lock bits) at a negative offset, an 8-byte **MethodTable pointer** (where the reference points), then the fields. The minimum object size is 24 bytes. Arrays add a length field; an array of references holds 8-byte references to objects elsewhere. A `List<MyClass>` traversal therefore loads a reference, then jumps to the object: one dependent cache miss per element in the worst case (unit 06).

**Value types** (Richter ch 5, Hejlsberg ch 11). A `struct` is stored inline: in a local (register or stack), in the containing object's fields, or contiguously in an array. No header, no MethodTable pointer, no separate GC object. Assignment copies all fields. **Boxing** (conversion to `object` or to a non-generic interface) allocates a heap object with header + MethodTable + a copy; **unboxing** copies back.

**Field layout and alignment** (CS:APP §3.9.3). Each primitive is aligned to its size; the struct's alignment is its largest field's; padding is inserted between fields and at the end so arrays stay aligned. Field order changes the size: `{byte, long, byte}` is 24 bytes sequential, `{long, byte, byte}` is 16.
- Classes use **auto** layout: the runtime reorders fields to minimize padding (references first).
- Structs default to `LayoutKind.Sequential`; the guarantee is about the unmanaged (marshaled) layout. For structs containing references the runtime is free to reorder managed fields. Use `LayoutKind.Auto` to let it pack, `Explicit` + `[FieldOffset]` for exact control (unions, interop), `Pack` and `Size` to change alignment and total size (unit 11 uses `Size` for padding against false sharing).
- `Unsafe.SizeOf<T>()` gives the managed size; ObjectLayoutInspector (Sergey Teplyakov, GitHub) prints field offsets **[tool URL not verified]**.

**Struct design rules** (Wagner items 3-5, Kokosa ch 13).
- Make structs `readonly` when they are values (item 3): the compiler then never makes defensive copies when calling members on an `in` parameter or a `readonly` field.
- Pass large structs by reference: `in` (read-only), `ref readonly`, or `ref`. A copy of a 64-byte struct per call can cost more than the work.
- The zero-initialized state must be valid (item 5): arrays and `default` produce it.
- Default `ValueType.Equals`/`GetHashCode` can use reflection and boxing (when the struct has references or padding); implement `IEquatable<T>` or use `record struct`, especially for dictionary keys.
- `ref struct` (e.g. `Span<T>`) can only live on the stack: no boxing, no fields in classes, no capture in lambdas or `async` state (unit 08).
- `[InlineArray(N)]` (C# 12 / .NET 8) gives a fixed-size buffer of any element type inside a struct, usable as a `Span<T>`, without `unsafe`.

**Avoiding boxing.** Generic constraints (`where T : struct, IComparable<T>`) make the JIT emit a *constrained* call: direct, inlinable, no allocation (unit 03). Non-generic collections (`ArrayList`, `Hashtable`), non-generic interfaces (`IComparable`), `object` parameters, `params object[]`, and `Enum` used through `object` all box. `[MemoryDiagnoser]` shows it as a non-zero `Allocated`.

**AoS vs. SoA** (Fabian ch 1, 4, 8). Array-of-structures `Particle[]` stores each entity's fields together; structure-of-arrays stores each field in its own array (`float[] X, Y, Vx, Vy`). If a hot loop reads 2 of 8 fields, AoS fetches 4 times more bytes than it uses; SoA streams only what is used, gives stride-1 access per field, and is the layout SIMD needs (unit 10). AoS is better when every access touches all fields of one entity (random lookups by id).

**Data-oriented design** (Fabian ch 1, 4, 8, 9).
- Data first: describe the transforms the program applies, then lay out data so each transform streams through memory.
- Component-based objects / ECS (ch 4): an entity is an index; each component type lives in its own dense array; systems iterate the arrays.
- Existence-based processing (Fabian ch 3, Existential Processing, optional): keep separate arrays for "alive" vs. "dead" instead of a `bool IsAlive` checked in every iteration (removes a branch and dead bytes).
- Hot/cold splitting: move rarely used fields out of the hot struct.
- Indices instead of references: an `int` handle is 4 bytes, survives compaction, and the GC does not trace it (unit 09).
- Helping the compiler (ch 9): avoid aliasing through fields, keep loop bodies simple, give the optimizer local values.

## Common pitfalls

- Making a large mutable struct and modifying a *copy* (`list[i].X = 1` does not compile; `var p = arr[i]; p.X = 1;` silently changes nothing in the array).
- Structs larger than a few dozen bytes passed by value through many calls.
- Calling a method on a non-`readonly` struct through an `in` parameter: hidden defensive copy per call.
- Struct dictionary keys without `IEquatable<T>`: boxing and reflection on every lookup.
- Converting everything to structs: a struct with reference fields still causes pointer chasing, and shared mutable state needs a class.
- Measuring SoA with a loop that touches every field: the AoS layout was already optimal for that access pattern.
- Using `List<T>` of structs and indexing `list[i]` to mutate (returns a copy); use `CollectionsMarshal.AsSpan(list)` and `ref`.

## Code patterns

The lab's three layouts:

```csharp
public sealed class ParticleC { public float X, Y, Vx, Vy; }         // class AoS: header + MT + 16 B, scattered
public struct ParticleS { public float X, Y, Vx, Vy; }               // struct AoS: 16 B, contiguous

public sealed class ParticlesSoA(int n)                              // SoA: one array per field
{
    public readonly float[] X = new float[n], Y = new float[n], Vx = new float[n], Vy = new float[n];
}
```

Update loops, in place, no allocation:

```csharp
static void Step(ParticleS[] ps, float dt)
{
    foreach (ref ParticleS p in ps.AsSpan())        // ref iteration: no copies
    {
        p.X += p.Vx * dt;
        p.Y += p.Vy * dt;
    }
}

static void Step(ParticlesSoA s, float dt)
{
    Span<float> x = s.X, vx = s.Vx;
    for (int i = 0; i < x.Length; i++) x[i] += vx[i] * dt;   // stride-1, vectorizable by hand (unit 10)
    Span<float> y = s.Y, vy = s.Vy;
    for (int i = 0; i < y.Length; i++) y[i] += vy[i] * dt;
}
```

Readonly struct, `in` parameters, equality without boxing:

```csharp
public readonly record struct Vec3(double X, double Y, double Z)     // record struct implements IEquatable<Vec3>
{
    public static double Dot(in Vec3 a, in Vec3 b) => a.X * b.X + a.Y * b.Y + a.Z * b.Z;
}
```

Layout control and inline buffers:

```csharp
[StructLayout(LayoutKind.Sequential, Pack = 1)]
public struct WireHeader { public byte Version; public uint Length; }   // 5 bytes, unaligned access

[InlineArray(8)]
public struct Floats8 { private float _e0; }                           // Span<float> s = buf;

int size = Unsafe.SizeOf<ParticleS>();                                 // 16
```

Mutating a `List<struct>` in place:

```csharp
Span<ParticleS> span = CollectionsMarshal.AsSpan(list);   // do not add/remove while holding it
for (int i = 0; i < span.Length; i++) span[i].X += 1;
```

## Self-check questions

1. How many bytes does a `ParticleC` object occupy on 64-bit, and how many does `ParticleS` occupy inside an array?
2. Reorder `struct { byte a; long b; byte c; int d; }` to minimize its size; give both sizes.
3. Which of these box: `object o = 5;`, `IComparable c = 5;`, `Compare<T>(T x) where T : IComparable<T>` called with `int`, `$"{5}"` in C# 10+?
4. When does calling a method on an `in` parameter make a defensive copy, and how do you prevent it?
5. A loop reads `X` and `Vx` of 1M particles with 8 float fields each. Estimate bytes fetched per useful byte for AoS and for SoA.
6. When is AoS the better layout?
7. Why does replacing object references with `int` indices help both the cache and the GC?
8. What does `[InlineArray]` give you that a `float[]` field does not?
