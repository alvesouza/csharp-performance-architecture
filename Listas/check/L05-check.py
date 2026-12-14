"""Reproduce every number in the L05 answer key (lista-L05-branch-prediction.tex). Run: python L05-check.py"""
from math import isclose, trunc

def close(a, b, tol=5e-3):
    assert isclose(a, b, abs_tol=tol), (a, b)

# Q1 CS:APP PP 3.19 (and the section's own example 8 / 17.5 -> 19)
tmp = lambda t_ok, t_ran: 2 * (t_ran - t_ok)
assert tmp(8, 17.5) == 19 and tmp(25, 45) == 40 and 25 + tmp(25, 45) == 65
# Q2 CS:APP PP 3.20: (x<0 ? x+15 : x) >> 4 == x/16 truncated, for every 16-bit x
for x in range(-32768, 32768):
    t = x + 15 if x < 0 else x
    assert t >> 4 == trunc(x / 16)
# Q4 H&P 3.18
f, hit, acc = 0.15, 0.90, 0.90
miss, hit_ok, hit_bad = f * (1 - hit), f * hit * acc, f * hit * (1 - acc)
close(miss, 0.015, 1e-9); close(hit_ok, 0.1215, 1e-9); close(hit_bad, 0.0135, 1e-9)
stalls_btb = miss * 3 + hit_ok * 0 + hit_bad * 4; close(stalls_btb, 0.099, 1e-9)
stalls_fixed = f * 2; close(stalls_fixed, 0.30, 1e-9)
speedup = (1 + stalls_fixed) / (1 + stalls_btb); close(speedup, 1.183, 1e-3)
close(1.30 / 1.097, 1.185, 1e-3)   # the manual's rounded denominator
# Q5 Stallings 12.16 (Table 12.5)
t1, t2, t3 = 0.725, 0.098, 0.177
assert isclose(t1 + t2 + t3, 1.0)
env = {"scientific": (0.20, 0.432, 0.368), "commercial": (0.40, 0.243, 0.357), "systems": (0.35, 0.325, 0.325)}
res = {}
for k, (unc, went, inl) in env.items():
    assert isclose(unc + went + inl, 1.0)
    res[k] = t1 * (unc + went) + t2 * 0.91 + t3 * 1.0
close(res["scientific"], 0.7244, 1e-4); close(res["commercial"], 0.7324, 1e-4); close(res["systems"], 0.7556, 1e-4)
# Q6 expected cost n*p*P
n, P, f_hz = 1 << 20, 17, 4.0e9
extra = n * 0.5 * P; assert extra == 8_912_896
close(extra / f_hz * 1e3, 2.228, 1e-3)          # ms
close(0.5 * P, 8.5); close(0.5 * P / 4.0, 2.125)  # cycles and ns per element
close(n * 0.01 * P / f_hz * 1e6, 44.56, 0.01)    # p = 1 %: microseconds
# Q7 overflow threshold of the mask for int
INT_MAX = 2**31 - 1
assert 127 - INT_MAX - 1 == -2147483521
# Q8 Bakhvalov 2e ch 10 Q1: the clamp min(v, 50) into a 51-entry table equals the if-chain
def chain(v):
    for k, hi in enumerate((10, 20, 30, 40, 50)):
        if v < hi:
            return k
    return -1
table51 = [v // 10 for v in range(50)] + [-1]
for v in list(range(0, 100_000)) + [2**31, 2**32 - 2, 2**32 - 1]:
    assert table51[min(v, 50)] == chain(v)
close(0.3 * 17, 5.1)   # ~5 cycles/call at p = 0.3 (min(p, 1-p) * P, P = 17)
print("L05: all checks passed")
