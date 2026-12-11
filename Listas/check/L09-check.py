"""L09 check: reproduces every number in the answer key of lista-L09-gc-internals.tex.

Run: python Listas/check/L09-check.py   (deterministic, no inputs)
GC facts observed at run time (generations, finalization, allocated bytes) are asserted by the
C# program in Listas/check/L09/GcFacts (dotnet run -c Release).
"""
from math import isclose, ceil, exp

MiB = 2**20

# Q2 (MOS 4e 3.3): compaction of 4 GB, 4 ns per 32-bit read or write.
words = 4 * 2**30 // 4
t = words * (4 + 4) * 1e-9
assert words == 2**30 and abs(t - 8.59) < 0.01
assert isclose(4e9 / 4 * 8e-9, 8.0)                       # decimal GB
assert isclose(4 / 8e-9, 5e8)                              # 500 MB/s effective copy rate
# course reading: copying 2 MiB of gen0 survivors at 10 GB/s
assert abs(2 * MiB / 10e9 * 1e3 - 0.21) < 0.01            # ms


# Q3 (MOS 4e 3.4): placement into holes.
def place(holes, reqs, policy):
    holes = list(holes)
    out, last = [], 0
    for r in reqs:
        idx = None
        if policy == "first":
            idx = next(i for i, h in enumerate(holes) if h >= r)
        elif policy == "best":
            idx = min((h, i) for i, h in enumerate(holes) if h >= r)[1]
        elif policy == "worst":
            idx = max((h, -i) for i, h in enumerate(holes) if h >= r)
            idx = -idx[1]
        elif policy == "next":
            n = len(holes)
            idx = next((last + j) % n for j in range(n) if holes[(last + j) % n] >= r)
        out.append(holes[idx])
        holes[idx] -= r
        last = idx
    return out

H = [10, 4, 20, 18, 7, 9, 12, 15]
R = [12, 10, 9]
assert place(H, R, "first") == [20, 10, 18]
assert place(H, R, "best") == [12, 10, 9]
assert place(H, R, "worst") == [20, 18, 15]
assert place(H, R, "next") == [20, 18, 9]

# Q4 (original): generational arithmetic.
alloc, budget0, s0 = 300, 30, 0.02                        # MB/s, MB, gen0 survival
gc0_per_s = alloc / budget0
into_gen1 = alloc * s0
assert gc0_per_s == 10 and isclose(into_gen1, 6.0)
gen1_every = 12 / into_gen1
assert isclose(gen1_every, 2.0)
into_gen2 = 0.25 * 12 / gen1_every
assert isclose(into_gen2, 1.5)
assert isclose(600 / into_gen2, 400.0)
# survival 5 %
into_gen1b = alloc * 0.05
assert isclose(into_gen1b, 15.0) and isclose(12 / into_gen1b, 0.8)
into_gen2b = 0.25 * into_gen1b
assert isclose(into_gen2b, 3.75) and isclose(600 / into_gen2b, 160.0)
# copied bytes per second by gen0 + gen1 GCs (compacting): 2 % vs 5 %
assert isclose(into_gen1 + into_gen2, 7.5) and isclose(into_gen1b + into_gen2b, 18.75)

# Q5 (original, hard): card table.
slots, ref, card = 2**20, 8, 256
C = slots * ref // card
assert C == 32768
k = 10_000
seq_cards = ceil(k * ref / card)
assert seq_cards == 313
exp_cards = C * (1 - (1 - 1 / C) ** k)
assert abs(exp_cards - 8618.6) < 0.5
assert abs(C * (1 - exp(-k / C)) - exp_cards) < 0.2      # Poisson approximation
scan_bytes = exp_cards * card
assert abs(scan_bytes / MiB - 2.104) < 0.001              # MiB of gen2 slots to scan
assert abs(seq_cards * card / 1024 - 78.25) < 1e-9         # KiB
assert abs(exp_cards / seq_cards - 27.5) < 0.1
# 100,000 random stores: almost every card dirty
assert abs(C * (1 - (1 - 1 / C) ** 100_000) / C - 0.953) < 0.001

# Q6 (original): LOH churn.
req_s, buf_kb = 400, 256
loh_rate = req_s * buf_kb / 1024                          # MB/s (1 MB = 1024 KB here)
assert isclose(loh_rate, 100.0)
loh_budget = 200
assert isclose(loh_budget / loh_rate, 2.0) and isclose(60 / (loh_budget / loh_rate), 30.0)
chunk = 64 * 1024
assert chunk < 85_000 and 256 * 1024 // chunk == 4

# Q8 (original, hard): graph vs struct array, sizes observed by GcFacts.
N = 1_000_000
node_obj = 8 + 8 + 8 + 4 + 4                               # header, MT, ref, float, padding
assert node_obj == 32 and node_obj * N == 32_000_000
arr = 24 + 8 * N
assert arr == 8_000_024 and isclose(32_000_000 / 8_000_024, 4.0, rel_tol=1e-5)
observed_graph_ms = (199.25, 131.11, 141.08, 162.43)       # four runs, this machine
observed_arr_ms = (0.61, 0.73, 0.64, 0.84)
ratio_lo = min(observed_graph_ms) / max(observed_arr_ms)
assert ratio_lo > 150

# Q9 (original): mid-life crisis counter table (per minute).
g0, g1, g2 = 480, 120, 12
assert g1 / g0 == 0.25 and g2 / g1 == 0.10
assert isclose(60 / g2, 5.0)                               # s between gen2 GCs
promoted_per_gen1 = 9                                       # MB
rate_into_gen2 = g1 * promoted_per_gen1 / 60
assert isclose(rate_into_gen2, 18.0)                       # MB/s
assert isclose(rate_into_gen2 * 60 / g2, 90.0)             # MB promoted between gen2 GCs
assert isclose(1290 - 1200, 90)                            # heap saw-tooth amplitude, MB
alloc_mb_s = 250
assert isclose(alloc_mb_s * 60 / g0, 31.25)                # MB allocated per gen0 GC

# Q10 (original): container sizing.
limit = 512
assert isclose(max(20, 0.75 * limit), 384)

print("L09 check: all assertions passed")
