"""L14 check: reproduces every number in the answer key of lista-L14-aot-profiling-capstone.tex.

Run: python Listas/check/L14-check.py   (deterministic, no inputs)
The C# programs of Question 11 live in Listas/check/L14/ (see the comments there).
"""
from math import sqrt, isclose


def amdahl(alpha: float, k: float) -> float:
    """CS:APP Eq. (1.1): speedup when a fraction alpha of the time is sped up by k."""
    return 1.0 / ((1.0 - alpha) + alpha / k)


# Q1 (CS:APP PP 1.1): 2,500 km at 100 km/h; 1,500 km (Montana) at 150 km/h.
t_old = 2500 / 100
t_new = 1000 / 100 + 1500 / 150
assert isclose(t_old / t_new, 1.25) and isclose(amdahl(0.6, 1.5), 1.25)
t_target = t_old / 1.67                    # 14.97 h; the book rounds 1.67 to 5/3 -> 15 h
assert isclose(t_old / (5 / 3), 15.0)
v_montana = 1500 / (15.0 - 10.0)
assert isclose(v_montana, 300.0)
assert isclose(amdahl(0.6, 300 / 100), 25 / 15)          # k = 3 gives exactly 5/3
assert abs(t_target - 14.97) < 0.01

# Q2 (CS:APP PP 1.2): S = 4, alpha = 0.9 -> k.
k = 0.9 / (1 / 4 - 0.1)
assert isclose(k, 6.0) and isclose(amdahl(0.9, 6.0), 4.0)
assert isclose(1 / (1 - 0.9), 10.0)                       # S_inf bound

# Q7 (CS:APP PP 7.4 / 7.5): PC-relative relocation.
def pc32(addr_s: int, offset: int, addr_sym: int, addend: int) -> tuple[int, int]:
    refaddr = addr_s + offset
    return refaddr, (addr_sym + addend - refaddr) & 0xFFFFFFFF

ref, val = pc32(0x4004D0, 0xF, 0x4004E8, -4)              # PP 7.4: call to sum in main
assert ref == 0x4004DF and val == 0x5
assert 0x4004E3 + val == 0x4004E8                         # PC after the call + displacement
ref, val = pc32(0x4004D0, 0xA, 0x4004E8, -4)              # PP 7.5: call to swap in m.o
assert ref == 0x4004DA and val == 0xA
assert val.to_bytes(4, "little").hex(" ") == "0a 00 00 00"
assert 0x4004D9 + 5 + val == 0x4004E8                     # call at 0x4004d9, next PC 0x4004de

# Q8 (original): flame-graph table, 2,000 samples.
excl = {"Main": 20, "ReadLines": 40, "StreamReader.ReadLine": 260, "ParseLine": 150,
        "string.Split": 500, "double.Parse": 250, "GC (allocation)": 300,
        "Aggregate": 80, "Dictionary.FindValue": 400}
total = sum(excl.values())
assert total == 2000
incl = {"ReadLines": 40 + 260, "ParseLine": 150 + 500 + 250 + 300, "Aggregate": 80 + 400}
assert incl == {"ReadLines": 300, "ParseLine": 1200, "Aggregate": 480}
assert 20 + sum(incl.values()) == 2000
assert max(excl, key=excl.get) == "string.Split" and excl["string.Split"] / total == 0.25
assert max(incl, key=incl.get) == "ParseLine" and incl["ParseLine"] / total == 0.6
# (b) option A: span parsing; Split 500 -> 100, GC 300 -> 0: ParseLine 1200 -> 500.
new_parse = 150 + 100 + 250 + 0
assert new_parse == 500
sA = total / (total - incl["ParseLine"] + new_parse)
assert isclose(sA, amdahl(0.6, 1200 / 500)) and abs(sA - 1.538) < 5e-4
# option B: dictionary 4x faster (400 samples).
sB = amdahl(400 / 2000, 4)
assert abs(sB - 1.176) < 5e-4 and isclose(total / (total - 300), sB)
# option C: ReadLines made free (300 samples).
sC = amdahl(300 / 2000, float("inf"))
assert abs(sC - 1.176) < 5e-4
# A + B together.
sAB = total / (total - 700 - 300)
assert isclose(sAB, 2.0)
# (c) bound if ParseLine took zero time.
assert isclose(amdahl(0.6, float("inf")), 2.5)

# Q9 (original): sampling-profiler statistics, 1 kHz sampling, 95 % normal interval.
z = 1.96
n = 10 * 1000                          # 10 s at 1 kHz on one thread
p = 0.05
se = sqrt(p * (1 - p) / n)
assert abs(se - 0.002179) < 1e-6
assert abs(z * se - 0.00427) < 1e-5                       # +-0.43 percentage points
# samples needed for +-10 % relative error on a 2 % function
p2, rel = 0.02, 0.10
n_req = z**2 * (1 - p2) / (p2 * rel**2)
assert abs(n_req - 18823.84) < 0.01
assert abs(n_req / 1000 - 18.8) < 0.05                     # seconds at 1 kHz
# with 8 busy threads sampled each period: 8x the samples per second
assert abs(n_req / 8000 - 2.35) < 0.01
# a 0.5 % function in the 10 s profile: expected samples and relative error
p3 = 0.005
assert isclose(p3 * n, 50.0)
rel3 = z * sqrt(p3 * (1 - p3) / n) / p3
assert abs(rel3 - 0.2765) < 1e-3

# Q10 (original): startup cost share for the CLI tool.
runs, work_ms = 5000, 50
for startup_ms in (60, 260):            # orders of magnitude observed in Q11 (AOT vs JIT)
    share = startup_ms / (startup_ms + work_ms)
    if startup_ms == 60:
        assert abs(share - 0.545) < 1e-3
    else:
        assert abs(share - 0.839) < 1e-3
saved_s = runs * (260 - 60) / 1000
assert isclose(saved_s, 1000.0)

# Q11 (original): observed sizes of the published files (bytes, this machine, .NET 10.0.1).
aot_exe, jit_dll, jit_host = 2_263_552, 16_896, 162_304
assert abs(aot_exe / 2**20 - 2.16) < 0.01
assert abs(aot_exe / jit_dll - 134) < 1

print("L14 check: all assertions passed")
