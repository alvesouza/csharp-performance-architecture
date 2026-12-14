"""Reproduce every number in the L06 answer key (lista-L06-memory-hierarchy.tex).
A small set-associative LRU cache simulator replays each access pattern. Run: python L06-check.py"""
from math import log2, isclose, sqrt, floor


class Cache:
    """(S, E, B) cache with LRU replacement; access(addr) -> True on hit."""
    def __init__(self, S, E, B):
        self.S, self.E, self.B = S, E, B
        self.sets = [[] for _ in range(S)]      # each set: list of tags, most recent last
        self.hits = self.misses = 0

    def access(self, addr):
        blk = addr // self.B
        s, tag = blk % self.S, blk // self.S
        lines = self.sets[s]
        if tag in lines:
            lines.remove(tag); lines.append(tag); self.hits += 1; return True
        if len(lines) == self.E:
            lines.pop(0)
        lines.append(tag); self.misses += 1; return False


def geometry(m, C, B, E):
    S = C // (B * E); s = int(log2(S)); b = int(log2(B))
    return S, m - s - b, s, b

# Q2 CS:APP PP 6.9
assert geometry(32, 1024, 4, 1) == (256, 22, 8, 2)
assert geometry(32, 1024, 8, 4) == (32, 24, 5, 3)
assert geometry(32, 1024, 32, 32) == (1, 27, 0, 5)

# Q3 CS:APP PP 6.12-6.15: 13-bit addresses, B=4, S=8, E=2; table of valid tags per set
valid = {0: {0x09: [0x86, 0x30, 0x3F, 0x10]}, 1: {0x45: [0x60, 0x4F, 0xE0, 0x23], 0x38: [0x00, 0xBC, 0x0B, 0x37]},
         2: {}, 3: {0x32: [0x12, 0x08, 0x7B, 0xAD]}, 4: {0xC7: [0x06, 0x78, 0x07, 0xC5], 0x05: [0x40, 0x67, 0xC2, 0x3B]},
         5: {0x71: [0x0B, 0xDE, 0x18, 0x4B]}, 6: {0x91: [0xA0, 0xB7, 0x26, 0x2D]}, 7: {0xDE: [0x12, 0xC0, 0x88, 0x37]}}
def lookup(a):
    co, ci, ct = a & 3, (a >> 2) & 7, a >> 5
    line = valid[ci].get(ct)
    return co, ci, ct, (line[co] if line else None)
assert lookup(0x0D53) == (0x3, 0x4, 0x6A, None)
assert lookup(0x0CB4) == (0x0, 0x5, 0x65, None)
assert lookup(0x0A31) == (0x1, 0x4, 0x51, None)
assert format(0x0D53, '013b') == '0110101010011'

# Q4 CS:APP PP 6.17: src at 0, dst at 16, int 4 B, direct-mapped, B = 8
def transpose(C):
    c = Cache(C // 8, 1, 8); res = {}
    for i in range(2):
        for j in range(2):
            res[('src', i, j)] = c.access(4 * (2 * i + j))          # read src[i][j]
            res[('dst', j, i)] = c.access(16 + 4 * (2 * j + i))     # write dst[j][i] (write-allocate)
    return {k: 'h' if v else 'm' for k, v in res.items()}
r16, r32 = transpose(16), transpose(32)
assert [r16[('src', i, j)] for i in range(2) for j in range(2)] == ['m', 'm', 'm', 'h']
assert [r16[('dst', i, j)] for i in range(2) for j in range(2)] == ['m', 'm', 'm', 'm']
assert [r32[('src', i, j)] for i in range(2) for j in range(2)] == ['m', 'h', 'm', 'h']
assert [r32[('dst', i, j)] for i in range(2) for j in range(2)] == ['m', 'h', 'm', 'h']

# Q5 CS:APP PP 6.19 (and 6.18/6.20 for comparison): grid[32][32] of {int x, y} at 0, 2048-B DM cache, B = 32
def addr(i, j, field):
    return (32 * i + j) * 8 + 4 * field
def run(C, pattern):
    c = Cache(C // 32, 1, 32)
    for a in pattern: c.access(a)
    return c.hits, c.misses
p619 = [addr(j, i, f) for i in range(31, -1, -1) for j in range(31, -1, -1) for f in (0, 1)]
assert run(2048, p619) == (1024, 1024)
# Twice as big (4096 B) still holds only half of the 8192-B grid: rows j and j+16 collide.
assert run(4096, p619) == (1024, 1024)
assert run(8192, p619) == (1792, 256)          # only a cache holding the whole grid reaches 7/8
# The printed solution (p. 702) reasons with two structs per line (2nd-ed. 16-byte blocks);
# with B = 32 a line holds four 8-byte structs:
assert 32 // 8 == 4 and 32 * 32 * 8 == 8192

# Q6 Bakhvalov 2e ch 3 Q3/4/7/8: 16 ints per 64-B line; Golden Cove TLB reach (book p. 71)
assert 64 // 4 == 16
assert 96 * 4 == 384 and 2048 * 4 == 8 * 1024 and 32 * 2 == 64   # KB, KB, MB

# Q7 original: misses per inner-loop iteration (doubles, B bytes), large n
for B, (ijk, ikj, jki) in {32: (1.25, 0.5, 2.0), 64: (1.125, 0.25, 2.0)}.items():
    assert isclose(1 + 8 / B, ijk) and isclose(16 / B, ikj) and jki == 2.0
n = 1024
assert 0.25 * n ** 3 == 268_435_456 and 2.0 * n ** 3 == 2_147_483_648

# Q8 original: tile size from 3 b^2 8 <= C
assert floor(sqrt(1024 * 1024 / 24)) == 209 and floor(sqrt(48 * 1024 / 24)) == 45
assert 3 * 208 ** 2 * 8 == 1_038_336 and 3 * 40 ** 2 * 8 == 38_400

# Q10 original: column walk of a 64 x 8 tile of doubles, rows of 4096 (or 4104) doubles, 32 KiB 8-way L1
def tile_walk(row_len):
    c = Cache(64, 8, 64)
    for j in range(8):
        for i in range(64):
            c.access((i * row_len + j) * 8)
    return c.hits, c.misses
assert tile_walk(4096) == (0, 512)
assert tile_walk(4104) == (448, 64)
assert len({((i * 4096 * 8) // 64) % 64 for i in range(64)}) == 1
assert len({((i * 4104 * 8) // 64) % 64 for i in range(64)}) == 64
print("L06: all checks passed")
