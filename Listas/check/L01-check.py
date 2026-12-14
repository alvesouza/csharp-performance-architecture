"""Reproduce every number in the L01 answer key (lista-L01-measurement.tex). Run: python L01-check.py"""
from math import sqrt, isclose
from scipy.stats import t as student_t

def amdahl(alpha, k):
    return 1.0 / ((1 - alpha) + alpha / k)

def close(a, b, tol=5e-3):
    assert isclose(a, b, abs_tol=tol), (a, b)

# Q1 CS:APP PP 1.1
close(25 / (1500 / 150 + 1000 / 100), 1.25)
close(amdahl(0.6, 1.5), 1.25)
close(amdahl(0.6, 3), 1.6667)          # 300 km/h -> k = 3
close(1500 / (25 / 1.67 - 10), 300, tol=2)
# Q2 CS:APP PP 1.2
k = 0.9 / (1 / 4 - 0.1); close(k, 6); close(amdahl(0.9, 6), 4)
# Q3 CS:APP PP 5.2
T = lambda n: (60 + 35 * n, 136 + 4 * n, 157 + 1.25 * n)
best = {n: min(range(3), key=lambda v: T(n)[v]) + 1 for n in range(0, 200)}
assert all(best[n] == 1 for n in range(0, 3)) and all(best[n] == 2 for n in range(3, 8)) \
    and all(best[n] == 3 for n in range(8, 200))
assert T(8) == (340, 168, 167) and T(3) == (165, 148, 160.75)
# Q4 H&P 1.13
close(0.5 + 10 * 0.5, 5.5); close(5 / 5.5, 0.909); close(amdahl(10 / 11, 10), 5.5)
# Q5 H&P 1.14
close(1 / 0.9, 1.111); tn = 0.7 + 0.2 / 2 + 0.1 * 1.5; close(tn, 0.95); close(1 / tn, 1.053)
close(0.1 / tn, 0.105); close(0.15 / tn, 0.158)
# Q6 Akinshin ch 4, "Lie with Small Samples": five runs per method, same benchmark
from statistics import mean, stdev, median
from scipy.stats import ttest_ind, mannwhitneyu
A, B = [58, 62, 57, 60, 66], [61, 67, 70, 77, 73]
assert all(a < b for a, b in zip(A, B))
close(mean(A), 60.6); close(mean(B), 69.6); close(stdev(A), 3.58); close(stdev(B), 6.07)
assert median(A) == 60 and median(B) == 70
close(mean(B) / mean(A) - 1, 0.149, 1e-3)        # "about 13 % faster" = 1 - 60.6/69.6
close(1 - mean(A) / mean(B), 0.129, 1e-3)
w = ttest_ind(A, B, equal_var=False); close(w.statistic, -2.86); close(w.pvalue, 0.027, 1e-3)
u = mannwhitneyu(A, B, alternative="two-sided"); assert u.statistic == 2; close(u.pvalue, 0.032, 1e-3)
close(0.5 ** 5, 0.03125, 1e-9); close(1 - (1 - 0.5 ** 5) ** 22, 0.503, 1e-3)
# Q7 BDN table
rows = {"ArrayLoop": (352.1, 3.3, 3.1), "SpanLoop": (349.0, 22.9, 21.4), "Unrolled4": (181.4, 1.8, 1.7)}
tq = student_t.ppf(0.9995, 14); close(tq, 4.1405, 1e-3)
fac = tq / sqrt(15); close(fac, 1.069, 1e-3)
cv = {m: s / mu for m, (mu, e, s) in rows.items()}
close(cv["ArrayLoop"], 0.0088, 1e-4); close(cv["SpanLoop"], 0.0613, 1e-4); close(cv["Unrolled4"], 0.0094, 1e-4)
for m, (mu, e, s) in rows.items():
    close(fac * s, e, 0.05)
N = 1_048_576
for m, cpe in {"ArrayLoop": 1.01, "SpanLoop": 1.00, "Unrolled4": 0.52}.items():
    close(rows[m][0] * 1e3 / N * 3.0, cpe, 0.006)
close(352.1 * 1e3 / N, 0.336, 1e-3); close(181.4 * 1e3 / N, 0.173, 1e-3)
close(181.4 / 352.1, 0.52); close(349.0 / 352.1, 0.99, 0.01)
# Q10 sweep
close(0.167 * 3.0, 0.50, 0.01); close(4 / 0.401, 9.98, 0.01); close(amdahl(0.4, 2), 1.25)
print("L01: all checks passed")
