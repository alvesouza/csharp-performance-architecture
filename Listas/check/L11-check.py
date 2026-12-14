"""L11 (multicore, coherence, memory model): reproduces and asserts every number in the answer key.

Run: python Listas/check/L11-check.py   (deterministic, no inputs)
"""
from fractions import Fraction as Fr

# ---------------------------------------------------------------- Q1: CS:APP PP 12.7 / 12.8
def run(order):
    """Interleave H/L/U/S/T of two badcnt threads (one iteration each); return final cnt."""
    cnt, rdx = 0, {1: None, 2: None}
    for ins in order:
        kind, t = ins[0], int(ins[1])
        if kind == "L": rdx[t] = cnt
        elif kind == "U": rdx[t] += 1
        elif kind == "S": cnt = rdx[t]
    return cnt

assert run(["H1", "L1", "H2", "L2", "U2", "S2", "U1", "S1", "T1", "T2"]) == 1          # PP 12.7
pp128 = {"A": "H1 L1 U1 S1 H2 L2 U2 S2 T2 T1", "B": "H2 L2 H1 L1 U1 S1 T1 U2 S2 T2",
         "C": "H1 H2 L2 U2 S2 L1 U1 S1 T1 T2"}

def unsafe(order):
    """True if some state has both threads inside their critical section (after L, before S)."""
    inside = {1: False, 2: False}
    for ins in order:
        k, t = ins[0], int(ins[1])
        if k == "L": inside[t] = True
        if inside[1] and inside[2]: return True
        if k == "S": inside[t] = False
    return False

verdict = {k: unsafe(v.split()) for k, v in pp128.items()}
assert verdict == {"A": False, "B": True, "C": False}
assert [run(v.split()) for v in pp128.values()] == [2, 1, 2]   # unsafe trajectory loses an update

# ---------------------------------------------------------------- Q4-Q6: H&P Figure 5.37 + simulator
LINES = 4
def line_of(addr): return (addr // 8) % LINES          # 0xAC00->0, AC08->1, AC10->2, AC18->3, AC20->0 ...

def initial():
    I, S, M = "I", "S", "M"
    caches = {
        0: {0: [I, 0xAC00, 0x0010], 1: [S, 0xAC08, 0x0008], 2: [M, 0xAC10, 0x0030], 3: [I, 0xAC18, 0x0010]},
        1: {0: [I, 0xAC00, 0x0010], 1: [M, 0xAC28, 0x0068], 2: [I, 0xAC10, 0x0010], 3: [S, 0xAC18, 0x0018]},
        3: {0: [S, 0xAC20, 0x0020], 1: [S, 0xAC08, 0x0008], 2: [I, 0xAC10, 0x0010], 3: [I, 0xAC18, 0x0010]},
    }
    mem = {0xAC00: 0x10, 0xAC08: 0x08, 0xAC10: 0x10, 0xAC18: 0x18, 0xAC20: 0x20, 0xAC28: 0x28, 0xAC30: 0x30}
    return caches, mem

IMPL = {1: dict(mem=100, cache=40, inv=15, wb=10), 2: dict(mem=100, cache=130, inv=15, wb=10)}

def access(caches, mem, core, op, addr, val=None, impl=1, mesi=False):
    """One CPU operation under the write-invalidate protocol of H&P Fig. 5.5 (MSI, or MESI).
    Returns stall cycles charged to the sequence (requester + owner write-back, as in the 5.2 example)."""
    c = IMPL[impl]
    ln = caches[core][line_of(addr)]
    others = [caches[k][line_of(addr)] for k in caches if k != core]
    holders = [o for o in others if o[1] == addr and o[0] != "I"]
    stall = 0
    hit = ln[1] == addr and ln[0] != "I"
    if op == "R":
        if hit: return 0, ln[2]
        if ln[0] == "M": stall += c["wb"]; mem[ln[1]] = ln[2]          # evict dirty victim
        owner = [o for o in holders if o[0] == "M"]
        if owner:
            o = owner[0]; stall += c["cache"] + c["wb"]; mem[addr] = o[2]; o[0] = "S"
        else:
            stall += c["mem"]
            for o in holders:
                if o[0] == "E": o[0] = "S"
        new = "E" if (mesi and not holders) else "S"
        ln[:] = [new, addr, mem[addr]]
        return stall, ln[2]
    # write
    if hit:
        if ln[0] == "S":
            stall += c["inv"]
            for o in holders: o[0] = "I"
        ln[0] = "M"; ln[2] = val
        return stall, None
    if ln[0] == "M": stall += c["wb"]; mem[ln[1]] = ln[2]
    owner = [o for o in holders if o[0] == "M"]
    if owner:
        o = owner[0]; stall += c["cache"] + c["wb"]; mem[addr] = o[2]
    else:
        stall += c["mem"]
    for o in holders: o[0] = "I"
    ln[:] = ["M", addr, val]
    return stall, None

# Q4 = H&P 5.1 (resulting line states)
def part(ops):
    caches, mem = initial()
    for core, op, addr, *v in ops: access(caches, mem, core, op, addr, *v)
    return caches, mem

cs, m = part([(0, "R", 0xAC20)]);       assert cs[0][0] == ["S", 0xAC20, 0x20]
cs, m = part([(0, "W", 0xAC20, 0x80)]); assert cs[0][0] == ["M", 0xAC20, 0x80] and cs[3][0][0] == "I"
cs, m = part([(3, "W", 0xAC20, 0x80)]); assert cs[3][0] == ["M", 0xAC20, 0x80]
cs, m = part([(1, "R", 0xAC10)])        # part (d): C0 holds AC10 in M with 0030
assert cs[1][2] == ["S", 0xAC10, 0x30] and cs[0][2] == ["S", 0xAC10, 0x30] and m[0xAC10] == 0x30
cs, m = part([(0, "W", 0xAC08, 0x48)]); assert cs[0][1] == ["M", 0xAC08, 0x48] and cs[3][1][0] == "I"
cs, m = part([(0, "W", 0xAC30, 0x78)]); assert cs[0][2] == ["M", 0xAC30, 0x78] and m[0xAC10] == 0x30
cs, m = part([(3, "W", 0xAC30, 0x78)]); assert cs[3][2] == ["M", 0xAC30, 0x78] and m[0xAC10] == 0x10

def stalls(ops, impl, mesi=False):
    caches, mem = initial()
    return sum(access(caches, mem, core, op, addr, *v, impl=impl, mesi=mesi)[0] for core, op, addr, *v in ops)

# worked example in the 5.2 statement
assert stalls([(1, "R", 0xAC10), (3, "R", 0xAC10)], 1) == 150
# Q5 = H&P 5.2
seqs52 = {
    "a": [(0, "R", 0xAC20), (0, "R", 0xAC28), (0, "R", 0xAC30)],
    "b": [(0, "R", 0xAC00), (0, "W", 0xAC08, 0x48), (0, "W", 0xAC30, 0x78)],
    "c": [(1, "R", 0xAC20), (1, "R", 0xAC28), (1, "R", 0xAC30)],
    "d": [(1, "R", 0xAC00), (1, "W", 0xAC08, 0x48), (1, "W", 0xAC30, 0x78)],
}
want52 = {"a": (260, 350), "b": (225, 225), "c": (200, 200), "d": (310, 310)}
for k, ops in seqs52.items():
    assert (stalls(ops, 1), stalls(ops, 2)) == want52[k], k
# Q6 = H&P 5.4 (Implementation 1; MSI vs MESI)
seqs54 = {
    "a": [(0, "R", 0xAC00), (0, "W", 0xAC00, 0x40)],
    "b": [(0, "R", 0xAC20), (0, "W", 0xAC20, 0x60)],
    "c": [(0, "R", 0xAC00), (0, "R", 0xAC20)],
    "d": [(0, "R", 0xAC00), (1, "W", 0xAC00, 0x60)],
    "e": [(0, "R", 0xAC00), (0, "W", 0xAC00, 0x60), (1, "W", 0xAC00, 0x40)],
}
want54 = {"a": (115, 100), "b": (115, 115), "c": (200, 200), "d": (200, 200), "e": (165, 150)}
for k, ops in seqs54.items():
    assert (stalls(ops, 1), stalls(ops, 1, mesi=True)) == want54[k], k

# ---------------------------------------------------------------- Q7: H&P 5.28 (32-byte lines, 4-byte ints)
n = 1 << 20
per_line = 32 // 4
assert per_line == 8
blocks = n // per_line
misses_interleaved = blocks * 4            # every block is fetched by all four processors
misses_blocked = blocks                    # each block fetched once, by its owner
assert misses_interleaved == n // 2 and misses_blocked == n // 8 and misses_interleaved // misses_blocked == 4
assert 4 * 4 <= 32                         # sum[0..3] (4 x 4 B) fit in one 32-byte line: false sharing
assert 8 * 4 == 32                         # padding sum[8*p] puts each partial sum on its own line

# ---------------------------------------------------------------- Q8: false-sharing layout arithmetic
assert 4 * 8 == 32                         # long[4] slots occupy 32 B: at most two 64-B lines
assert 4 * 128 == 512                      # PaddedLong[4]: 512 B, each slot alone in a 128-B pair of lines
assert 64 // 8 == 8                        # up to 8 adjacent longs share one 64-B line
ms = {"a": 6744, "b": 1075, "c": 185, "d": 60}   # one observed run of FalseSharing, PaddedLong offset 64 (i7-9750H, .NET 10)
assert round(ms["a"] / ms["c"], 1) == 36.5 and round(ms["b"] / ms["c"], 1) == 5.8 and round(ms["d"] / ms["c"], 2) == 0.32
# Proposition 3 (offset 64): for every 8-aligned start s, the value's 64-byte line lies inside [s, s+128); offset 0 does not.
for s0 in range(0, 512, 8):
    for off, inside in ((64, True), (0, False)):
        line = (s0 + off) // 64 * 64
        assert (s0 <= line and line + 64 <= s0 + 128) == inside or (off == 0 and s0 % 64 == 0)
assert -(-10_000_000 // 65536) == 153 and 10_000_000 // 65536 == 152
assert 4 * 50_000_000 == 2 * 10**8
assert round(1_074_314 / 2_000_000, 3) == 0.537            # MemoryModel litmus, one observed run

# ---------------------------------------------------------------- Q9: H&P 5.21
F = [(Fr(20, 100), 1), (Fr(20, 100), 2), (Fr(10, 100), 4), (Fr(5, 100), 6),
     (Fr(15, 100), 8), (Fr(20, 100), 16), (Fr(10, 100), 128)]
assert sum(f for f, _ in F) == 1
def t_new(p):  # fraction of T; a portion usable by up to P processors runs on min(P, p)
    return sum(f / min(P, p) for f, P in F)
t8, t32, tinf = t_new(8), t_new(32), sum(f / P for f, P in F)
assert abs(float(t8) - 0.389583) < 1e-6 and abs(float(1 / t8) - 2.5668) < 1e-4
assert abs(float(t32) - 0.367708) < 1e-6 and abs(float(1 / t32) - 2.7195) < 1e-4
assert abs(float(tinf) - 0.365365) < 1e-6 and abs(float(1 / tinf) - 2.7370) < 1e-4
manual32 = Fr(20,100) + Fr(20,100)/2 + Fr(10,100)/4 + Fr(5,100)/6 + Fr(15,100)/8 + Fr(30,100)/16
assert abs(float(manual32) - 0.370833) < 1e-6   # the manual's expression (0.3/16) for 32 processors

# ---------------------------------------------------------------- Q10: Amdahl, 6C/12T
f = 0.95
amdahl = lambda n: 1 / ((1 - f) + f / n)
assert abs(amdahl(6) - 4.8) < 1e-9
assert abs(amdahl(12) - 7.7419) < 1e-4
assert abs(1 / (1 - f) - 20) < 1e-9
T = {1: 12.0, 2: 6.4, 4: 3.5, 6: 2.6, 12: 2.3}
S = {k: T[1] / v for k, v in T.items()}
E = {k: S[k] / k for k in T}
assert abs(S[2] - 1.875) < 1e-9 and abs(E[2] - 0.9375) < 1e-9
assert abs(S[4] - 3.4286) < 1e-4 and abs(E[4] - 0.8571) < 1e-4
assert abs(S[6] - 4.6154) < 1e-4 and abs(E[6] - 0.7692) < 1e-4
assert abs(S[12] - 5.2174) < 1e-4 and abs(E[12] - 0.4348) < 1e-4
assert abs(S[12] / 6 - 0.8696) < 1e-4                         # efficiency per physical core
f_eff = (1 - 1 / S[6]) / (1 - 1 / 6)
assert abs(f_eff - 0.94) < 1e-9
assert abs(T[6] / T[12] - 1.1304) < 1e-4                      # SMT gain: +13 %
assert abs(S[6] / amdahl(6) - 0.9615) < 1e-4

print("L11 check: all assertions passed")
