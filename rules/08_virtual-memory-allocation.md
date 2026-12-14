# Unit 08 - Virtual memory, allocators and allocation-free C#

> **Class** - 08 (deck: Aula/class-08/class-08-virtual-memory-allocation.pdf; lab: Labs/lab-08-virtual-memory-allocation/)
> **Main book** - CS:APP 3e 9.1-9.10 (virtual memory, address translation, dynamic memory allocation, garbage collection); Kokosa 2e ch 2 Low-Level Memory Management, ch 5 Memory Partitioning, ch 6 Memory Allocation, ch 14 Advanced Techniques
> **Other refs** - MOS 4e ch 3 Memory Management; Watson 2e ch 2 Memory Management; Alls ch 4 Memory Management; Albahari ch 12 Disposal and Garbage Collection; Drepper, *What Every Programmer Should Know About Memory* (2007) §4 (Virtual Memory); Gregg, *Systems Performance* 2e (2021) Ch. 7 (Memory); Bakhvalov, *Performance Analysis and Tuning on Modern CPUs* 2e (2024) Ch. 3 (§3.7 Virtual Memory), Ch. 8 (§8.2 Dynamic Memory Allocation, §8.4 Reducing DTLB Misses); MS Learn *Memory and spans* <https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/>; `ArrayPool<T>` API <https://learn.microsoft.com/en-us/dotnet/api/system.buffers.arraypool-1>
> **Model course** - CMU 15-213 L11-14 (Virtual Memory: Concepts / Details; Dynamic Memory Allocation: Basic / Advanced) + malloclab; Cornell CS 3410 wk 3 (Heap & Allocation), wk 12 (Virtual Memory 1-2); MIT 6.172 L11-12 (Storage Allocation, Parallel Storage Allocation); Harvard CS 61 Malloc pset

---

## Learning goals

- Explain how a virtual address becomes a physical one (page table walk, TLB hit/miss, page fault) and what each step costs relative to a cache hit.
- Distinguish reserved, committed and resident memory, and read them in Task Manager / `dotnet-counters` (working set vs private bytes vs GC heap size).
- Describe the classic `malloc` designs (implicit/explicit/segregated free lists, coalescing, fragmentation) and contrast them with the .NET bump-pointer allocation context.
- Account for the full cost of a managed allocation: bump, zeroing, and the GC work it causes later.
- Write allocation-free hot paths with `Span<T>`, `stackalloc`, `ref struct`, pooling, `string.Create`, UTF-8 literals and `SearchValues<T>`, and prove it with `[MemoryDiagnoser]`.

## Key concepts

**Pages and translation (CS:APP 9.3-9.6).** The address space is cut into pages (4 KiB on x86-64 and most Arm64 OS configurations; 2 MiB / 1 GiB large pages exist). A virtual address splits into virtual page number (VPN) and offset. The MMU walks a multi-level page table (4 levels on x86-64) to find the physical page number. The **TLB** caches recent VPN→PPN translations; a TLB miss costs a page walk (several dependent memory reads, partly cached), a **page fault** costs a trap into the kernel (minor: page in memory, just map it; major: read from disk). **TLB reach** = entries × page size; data sets larger than the reach pay translation misses even when the data itself is cached.

**Reserve, commit, touch.** `VirtualAlloc(MEM_RESERVE)` / `mmap(PROT_NONE)` claims address range only; *commit* charges the page file / commit limit; the first *touch* faults the page in (zero-filled). The .NET GC reserves a large range up front and commits regions as needed, so "virtual size" is meaningless as a footprint metric: watch working set and GC heap size.

**Allocator design (CS:APP 9.9).** Goals in tension: throughput (ops/s) vs peak utilization $U_k = \max_{i \le k} P_i / H_k$ (max payload over heap size). Implicit free list (header with size + allocated bit, linear scan), explicit free list (doubly linked free blocks), segregated lists (size classes, near $O(1)$). Placement: first fit, next fit, best fit. Boundary tags make coalescing $O(1)$. **Internal fragmentation**: padding/headers inside a block; **external**: enough total free memory but no single block large enough.

**Bump allocation in .NET (Kokosa ch 6).** Each thread owns an *allocation context* (`alloc_ptr`, `alloc_limit`) inside a gen0 region. Allocating an object is: `ptr = alloc_ptr; alloc_ptr += size; if (alloc_ptr > alloc_limit) slow path`. The slow path hands out a new zeroed allocation quantum or triggers a GC. Consequence: allocation is cheap *now*; the bill (zeroing + collection + promotion) arrives later and shows up as GC time, not at the `new`.

**Object sizes.** Every reference-type instance has an object header + method-table pointer (16 B on 64-bit) before its fields; the minimum object is 24 B on 64-bit. Arrays add a length field. Objects of at least 85,000 B go to the LOH (MS Learn GC fundamentals) and are collected only with gen2 (unit 09).

**Allocation-free toolkit.**
- `Span<T>` / `ReadOnlySpan<T>`: a (ref, length) pair over arrays, `stackalloc` memory, native memory or strings. It is a `ref struct`: stack-only, cannot be boxed, stored in a class field, captured by a lambda, or live across an `await` (C# 13 lets `ref struct` locals appear in async methods only where they do not cross an `await`).
- `Memory<T>` / `ReadOnlyMemory<T>`: heap-storable counterpart; use it across `await`, call `.Span` inside synchronous sections.
- `stackalloc`: stack buffer, no GC, but bounded stack (1 MB default main-thread stack on Windows); never in loops, never sized by untrusted input. Use a threshold and fall back to the pool.
- `ArrayPool<T>.Shared.Rent(n)` returns an array of length **at least** `n`; slice to `n`; `Return` exactly once; never use after return. `MemoryPool<T>` wraps it in an `IMemoryOwner<T>`. `ObjectPool<T>` (Microsoft.Extensions.ObjectPool) pools expensive objects.
- `string.Create(length, state, (span, state) => ...)` writes a string in place with one allocation.
- `"text"u8` produces a `ReadOnlySpan<byte>` over UTF-8 data baked into the assembly (no allocation).
- `SearchValues<T>` (.NET 8+): precomputed, vectorized set for `IndexOfAny`.
- Span-based parsing: `int.Parse(ReadOnlySpan<char>)`, `Utf8Parser`, `MemoryExtensions.Split(ReadOnlySpan<char>, char)` (.NET 9+, yields `Range`s, no substrings).

**Measuring.** `[MemoryDiagnoser]` reports "Allocated" bytes per operation and Gen0/1/2 collections per 1,000 ops. `GC.GetAllocatedBytesForCurrentThread()` gives the same number in a test.

## Common pitfalls

- Reading "Allocated = 0 B" as "no memory cost": `stackalloc` and pooled buffers still touch cache lines and pages.
- Renting from `ArrayPool` and then using `array.Length` instead of the requested length: the array may be larger, and stale data from a previous renter is still there.
- Returning a pooled array twice, or keeping a `Span` over it after `Return`: silent data corruption, no exception.
- `stackalloc` inside a loop or with an unbounded size: `StackOverflowException`, which cannot be caught.
- `string.Split`, `Substring`, LINQ, closures, `params` arrays, boxing and `ToString()` in hot loops: each is a hidden allocation; check with `[MemoryDiagnoser]`, not by eye.
- Converting `Span` to an array (`ToArray()`) to "make the API happy": prefer the span overload; most BCL APIs have one since .NET Core 2.1.
- Pooling small, short-lived objects: gen0 bump allocation is often cheaper than a pool with synchronization; measure before pooling.
- Confusing virtual size with memory use; the GC's reservation is large by design.

## Code patterns

Stack buffer with a pooled fallback (the canonical shape used inside the BCL):

```csharp
using System.Buffers;

static int FormatValues(ReadOnlySpan<int> values, Span<char> destination)
{
    const int StackLimit = 256;           // 11 chars per int ("-2147483648") + separator
    char[]? rented = null;
    Span<char> scratch = values.Length * 12 <= StackLimit
        ? stackalloc char[StackLimit]
        : (rented = ArrayPool<char>.Shared.Rent(values.Length * 12));
    try
    {
        int written = 0;
        foreach (int v in values)
        {
            v.TryFormat(scratch[written..], out int n);
            written += n;
            scratch[written++] = ',';
        }
        scratch[..written].CopyTo(destination);
        return written;
    }
    finally
    {
        if (rented is not null) ArrayPool<char>.Shared.Return(rented);
    }
}
```

Allocation-free line parsing with span splitting (.NET 9+):

```csharp
static long SumFields(ReadOnlySpan<char> line)
{
    long sum = 0;
    foreach (Range r in line.Split(','))
        sum += int.Parse(line[r].Trim());   // ReadOnlySpan<char> overload: no substring
    return sum;
}
```

Building a string in place, and UTF-8 literals:

```csharp
static string Hex(ulong value) =>
    string.Create(16, value, static (span, v) => v.TryFormat(span, out _, "X16"));

static ReadOnlySpan<byte> Header => "GET /health HTTP/1.1\r\n"u8;   // no allocation
```

Precomputed search set:

```csharp
private static readonly SearchValues<char> Separators = SearchValues.Create(" \t,;|");

static int NextSeparator(ReadOnlySpan<char> s) => s.IndexOfAny(Separators);
```

`Memory<T>` across `await`, `Span<T>` inside:

```csharp
static async Task<int> CountNewlinesAsync(Stream s)
{
    using IMemoryOwner<byte> owner = MemoryPool<byte>.Shared.Rent(64 * 1024);
    Memory<byte> buffer = owner.Memory;
    int count = 0, read;
    while ((read = await s.ReadAsync(buffer)) > 0)
        count += buffer.Span[..read].Count((byte)'\n');
    return count;
}
```

## Self-check questions

1. A loop streams over a 4 GiB array with 4 KiB pages and a 1,536-entry L2 TLB. What is the TLB reach, and what changes with 2 MiB pages?
2. Why is a managed allocation cheaper than `malloc` at the call site, and where does the deferred cost appear?
3. Define internal and external fragmentation and give one allocator design choice that reduces each.
4. Why can a `Span<T>` not be a field of a class, and what do you use instead across an `await`?
5. `ArrayPool<byte>.Shared.Rent(1000)` returned an array of length 1024. Which bugs follow from writing `buffer.Length` in the rest of the method?
6. When is pooling objects slower than allocating them fresh in gen0?
7. Your benchmark reports 0 B allocated but 30% more time than the allocating version. Give two architectural explanations.
