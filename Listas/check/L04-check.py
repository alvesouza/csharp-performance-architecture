"""Reproduce every number in the L04 answer key (lista-L04-pipelines-ilp.tex). Run: python L04-check.py"""
from itertools import combinations
from math import isclose, ceil

def close(a, b, tol=5e-3):
    assert isclose(a, b, abs_tol=tol), (a, b)

# Q1 CS:APP PP 4.28: blocks A..F, register 20 ps; brute force every placement of registers
d = [80, 30, 60, 50, 70, 10]
def best(stages):
    res = []
    for cuts in combinations(range(1, 6), stages - 1):
        b = (0,) + cuts + (6,)
        st = [sum(d[b[i]:b[i + 1]]) for i in range(stages)]
        cycle = max(st) + 20
        res.append((cycle, cuts))
    return min(res)
assert best(2) == (190, (3,)) and best(3) == (130, (2, 4)) and best(4) == (110, (1, 3, 4))
for st, cyc, lat in [(2, 190, 380), (3, 130, 390), (4, 110, 440), (5, 100, 500)]:
    assert best(st)[0] == cyc and cyc * st == lat
close(1000 / 190, 5.26); close(1000 / 130, 7.69); close(1000 / 110, 9.09); close(1000 / 100, 10.0)
assert best(5)[0] == best(6)[0] == 100            # 5 stages already reach the 80+20 ps floor
# Q2 CS:APP PP 4.29
thr = lambda k: 1000 / (300 / k + 20)
close(thr(1), 3.125); close(thr(6), 14.29, 0.01); close(thr(10**9), 50, 1e-3)
# Q3 PP 5.5/5.6 (Fig 5.12: FP add L=3, FP mul L=5)
fadd, fmul = 3, 5
assert max(fmul, fadd) == 5 and fmul + fadd == 8
# Q4 PP 5.8: P multiplications on the critical path per 3 elements
for name, P in {"A1": 3, "A2": 2, "A3": 1, "A4": 1, "A5": 2}.items():
    print(name, round(5 * P / 3, 2))
close(5 * 3 / 3, 5.00); close(5 * 2 / 3, 3.33); close(5 * 1 / 3, 1.67)
# Q5/Q6 HW 5.13-5.15 (Haswell: 2 load units, FP add L=3, int add L=1)
assert fadd == 3 and 2 / 2 == 1.0
# Q7 accumulators: k >= L*C
assert ceil(4 * 2) == 8 and ceil(5 * 2) == 10 and ceil(3 * 1) == 3
print("L04: all checks passed")
