"""L08 answer-key numbers (lista-L08-virtual-memory-allocation). Run: python Listas/check/L08-check.py"""
import math

# Q1  CS:APP PP 9.2: PTEs = 2^n / P
K, M, G = 2**10, 2**20, 2**30
assert [2**n // P for n, P in [(12, 1*K), (16, 16*K), (24, 2*M), (36, 1*G)]] == [4, 4, 8, 64]

# Q2  MOS 3.17: 38-bit VA, 16-KB pages, 4-byte PTEs, two levels
off = int(math.log2(16*K)); vpn = 38 - off; second = int(math.log2(16*K // 4)); top = vpn - second
assert (off, vpn, second, top) == (14, 24, 12, 12)

# Q3  CS:APP HW 9.11 / 9.13 with Figure 9.20
tlb = {0: [(0x03, None, 0), (0x09, 0x0D, 1), (0x00, None, 0), (0x07, 0x02, 1)],
       1: [(0x03, 0x2D, 1), (0x02, None, 0), (0x04, None, 0), (0x0A, None, 0)],
       2: [(0x02, None, 0), (0x08, None, 0), (0x06, None, 0), (0x03, None, 0)],
       3: [(0x07, None, 0), (0x03, 0x0D, 1), (0x0A, 0x34, 1), (0x02, None, 0)]}
pt = {0x00: 0x28, 0x01: None, 0x02: 0x33, 0x03: 0x02, 0x04: None, 0x05: 0x16, 0x06: None, 0x07: None,
      0x08: 0x13, 0x09: 0x17, 0x0A: 0x09, 0x0B: None, 0x0C: None, 0x0D: 0x2D, 0x0E: 0x11, 0x0F: 0x0D}
cache = {0x0: (0x19, 1, [0x99, 0x11, 0x23, 0x11]), 0x1: (0x15, 0, None), 0x2: (0x1B, 1, [0x00, 0x02, 0x04, 0x08]),
         0x3: (0x36, 0, None), 0x4: (0x32, 1, [0x43, 0x6D, 0x8F, 0x09]), 0x5: (0x0D, 1, [0x36, 0x72, 0xF0, 0x1D]),
         0x6: (0x31, 0, None), 0x7: (0x16, 1, [0x11, 0xC2, 0xDF, 0x03]), 0x8: (0x24, 1, [0x3A, 0x00, 0x51, 0x89]),
         0x9: (0x2D, 0, None), 0xA: (0x2D, 1, [0x93, 0x15, 0xDA, 0x3B]), 0xB: (0x0B, 0, None),
         0xC: (0x12, 0, None), 0xD: (0x16, 1, [0x04, 0x96, 0x34, 0x15]), 0xE: (0x13, 1, [0x83, 0x77, 0x1B, 0xD3]),
         0xF: (0x14, 0, None)}

def translate(va):
    vpn, vpo = va >> 6, va & 0x3F
    tlbi, tlbt = vpn & 3, vpn >> 2
    hit = [p for (t, p, v) in tlb[tlbi] if v and t == tlbt]
    ppn = hit[0] if hit else pt[vpn]
    r = dict(vpn=vpn, tlbi=tlbi, tlbt=tlbt, tlb_hit=bool(hit), fault=ppn is None, ppn=ppn)
    if ppn is None:
        return r
    pa = (ppn << 6) | vpo
    co, ci, ct = pa & 3, (pa >> 2) & 0xF, pa >> 6
    tag, valid, blk = cache[ci]
    chit = bool(valid and tag == ct)
    r.update(pa=pa, co=co, ci=ci, ct=ct, cache_hit=chit, byte=blk[co] if chit else None)
    return r

assert translate(0x027C) == dict(vpn=0x09, tlbi=1, tlbt=2, tlb_hit=False, fault=False, ppn=0x17,
                                 pa=0x5FC, co=0, ci=0xF, ct=0x17, cache_hit=False, byte=None)
assert format(0x027C, '014b') == '00001001111100' and format(0x5FC, '012b') == '010111111100'
assert translate(0x0040) == dict(vpn=0x01, tlbi=1, tlbt=0, tlb_hit=False, fault=True, ppn=None)
# sanity: the book's own worked example (0x03d4 -> PA 0x354, byte 0x36) and PP 9.4 (0x03d7)
assert translate(0x03D4)['pa'] == 0x354 and translate(0x03D4)['byte'] == 0x36
assert translate(0x03D7)['byte'] == 0x1D

# Q4  MOS 3.11: 4-KB pages, 4-byte int, 64-entry TLB
ints_per_page = 4096 // 4
assert ints_per_page == 1024
M_min = ints_per_page
N_min = 64 * M_min + 1          # need ceil(N/M) >= 65 distinct pages per pass
assert math.ceil(N_min / M_min) == 65 and math.ceil((N_min - 1) / M_min) == 64
assert 64 * M_min * 4 == 256 * K   # X must exceed 256 KB

# Q5  MOS 3.16: effective address-translation time (ns)
t_hit, t_pte, t_fault = 1, 100, 6e6
p_hit, p_fault = 0.99, 0.0001
p_miss = 1 - p_hit - p_fault
t_eff = p_hit * t_hit + p_miss * (t_hit + t_pte) + p_fault * (t_hit + t_pte + t_fault)
assert abs(t_eff - 602.0) < 0.01, t_eff
t_simple = p_hit * t_hit + p_miss * t_pte + p_fault * t_fault
assert abs(t_simple - 601.98) < 0.01 and abs(p_fault * t_fault - 600) < 1e-9

# Q6  CS:APP HW 9.15: implicit list, 4-byte header, 8-byte alignment
def block(req): return max(8, -(-(req + 4) // 8) * 8)
rows = [(r, block(r), hex(block(r) | 1)) for r in (4, 7, 19, 22)]
assert rows == [(4, 8, '0x9'), (7, 16, '0x11'), (19, 24, '0x19'), (22, 32, '0x21')]

# Q7  CS:APP HW 9.16: explicit list, 4-byte words
def rnd(x, a): return -(-x // a) * a
free_min = 4 + 4 + 4 + 4                    # header + pred + succ + footer
res = []
for align in (4, 8):
    for footer in (True, False):
        alloc_min = rnd(4 + (4 if footer else 0) + 1, align)   # payload >= 1 byte
        res.append((align, footer, alloc_min, max(alloc_min, rnd(free_min, align))))
assert [r[2] for r in res] == [12, 8, 16, 8] and [r[3] for r in res] == [16, 16, 16, 16]

# Q8  TLB reach (original)
KiB, MiB, GiB = K, M, G
assert 64 * 4 * KiB == 256 * KiB and 1536 * 4 * KiB == 6 * MiB and 1536 * 2 * MiB == 3 * GiB
pages4k, pages2m = 4 * GiB // (4 * KiB), 4 * GiB // (2 * MiB)
assert (pages4k, pages2m) == (1_048_576, 2048)
assert (4 * KiB // 8, 2 * MiB // 8) == (512, 262_144)                  # doubles per page
assert abs(6 * MiB / (4 * GiB) - 0.00146) < 1e-5 and 3 * GiB / (4 * GiB) == 0.75

# Q9  object sizes on 64-bit .NET (header 8 + MT 8; arrays + 8-byte length; round up to 8; min 24)
def r8(x): return max(24, rnd(x, 8))
def arr(n, elem): return r8(24 + n * elem)
def string(n): return r8(8 + 8 + 4 + 2 * n + 2)
assert [r8(16), r8(16 + 4), r8(16 + 16)] == [24, 24, 32]
assert [arr(0, 1), arr(1, 1), arr(8, 1), arr(9, 1), arr(10, 4), arr(10, 8), string(10)] == [24, 32, 32, 40, 64, 104, 48]
LOH = 85_000
assert max(n for n in range(84_900, 85_001) if 24 + n < LOH) == 84_975
assert max(n for n in range(10_600, 10_700) if 24 + 8 * n < LOH) == 10_621

# Q10 ArrayPool: Rent(1000) observed length 1024; stale 0xFF bytes beyond 1000
assert 1000 + (1024 - 1000) * 255 == 7120

# Q11 allocations of string.Split + Trim on " 12, -7,300 ,4,  5"
line = " 12, -7,300 ,4,  5"
parts = line.split(',')
alloc = arr(len(parts), 8) + sum(string(len(p)) for p in parts) \
      + sum(string(len(p.strip())) for p in parts if p.strip() != p)
assert alloc == 336, alloc
assert sum(int(p) for p in parts) == 314
print("L08 checks: all assertions passed")
