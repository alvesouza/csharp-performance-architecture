"""Reproduce every number in the L07 answer key (lista-L07-data-oriented-layout.tex). Run: python L07-check.py
Struct layouts follow the x86-64 rule "a K-byte primitive at a multiple of K" (CS:APP 3.9.3);
L07/structs.c checks the same layouts with gcc, L07/Program.cs the C# sizes and allocations."""


def layout(fields):
    """fields: list of (name, size, align) -> (offsets, total size, alignment)."""
    off, offs, al = 0, {}, 1
    for name, size, a in fields:
        off = (off + a - 1) // a * a
        offs[name] = off
        off += size
        al = max(al, a)
    return offs, (off + al - 1) // al * al, al

PTR, LONG = (8, 8), (8, 8)
P1 = [("i", 2, 2), ("c", 4, 4), ("j", *PTR), ("d", *PTR)]
o, s, a = layout(P1); assert (list(o.values()), s, a) == ([0, 4, 8, 16], 24, 8)
o, s, a = layout([("i", 8, 4), ("c", 8, 1), ("s", 8, 2), ("j", *PTR)]); assert (list(o.values()), s) == ([0, 8, 16, 24], 32)
o, s, a = layout([("w", 16, 8), ("c", 16, 8)]); assert (list(o.values()), s) == ([0, 16], 32)
o, s, a = layout([("w", 16, 1), ("c", 16, 8)]); assert (list(o.values()), s) == ([0, 16], 32)
o, s, a = layout([("a", 64, 8), ("t", 24, 8)]); assert (list(o.values()), s, a) == ([0, 64], 88, 8)
rec = [("a", 8, 8), ("b", 4, 4), ("c", 1, 1), ("d", 2, 2), ("e", 8, 8), ("f", 8, 8), ("g", 4, 4), ("h", 8, 8)]
o, s, a = layout(rec); assert (list(o.values()), s) == ([0, 8, 12, 14, 16, 24, 32, 40], 48)
assert s - sum(f[1] for f in rec) == 5                     # 1 byte after c, 4 after g
rec2 = sorted(rec, key=lambda f: -f[1])
o, s, a = layout(rec2); assert s == 48 and max(o.values()) == 42

# Question 3 (PP 6.8): byte offsets within a 24-byte point {int vel[3]; int acc[3];}
clear2 = [o for j in range(3) for o in (4 * j, 12 + 4 * j)]
assert clear2 == [0, 12, 4, 16, 8, 20]

# Questions 4-5 (PP 6.18, 6.20): grid[32][32] of {int x, y}, 2048-B direct-mapped cache, B = 32
def run(C, pattern, B=32):
    lines = {}; hits = 0
    for a in pattern:
        blk = a // B; s = blk % (C // B)
        if lines.get(s) == blk: hits += 1
        else: lines[s] = blk
    return hits, len(pattern) - hits
addr = lambda i, j, f: (32 * i + j) * 8 + 4 * f
rev = range(31, -1, -1)
p618 = [addr(i, j, 0) for i in rev for j in rev] + [addr(i, j, 1) for i in rev for j in rev]
p620 = [addr(i, j, f) for i in rev for j in rev for f in (0, 1)]
assert run(2048, p618) == (1536, 512) and 512 / 2048 == 0.25
assert run(2048, p620) == (1792, 256) and 1792 / 2048 == 0.875
assert run(4096, p620) == (1792, 256)
assert 32 // 8 == 4                                        # four structs per 32-byte block

# Question 6: object and array sizes on 64-bit .NET (observed in Program.cs: 32, 16024, 8024)
assert 8 + 8 + 16 == 32 and 24 + 1000 * 16 == 16024 and 24 + 1000 * 8 == 8024

# Question 10: AoS vs SoA bytes for a loop that reads X and Vx of 1M particles with 8 float fields
n, fields = 1_000_000, 8
aos = n * fields * 4; soa = n * 2 * 4; useful = n * 2 * 4
assert aos == 32_000_000 and soa == 8_000_000 and aos / useful == 4 and soa / useful == 1
cls = n * (8 + 8 + 8 + fields * 4)                          # reference + header + MT + fields
assert cls == 56_000_000 and cls / useful == 7
print("L07: all checks passed")
