"""L10 check: reproduces every number in the answer key of lista-L10-simd-intrinsics.tex.

Run: python Listas/check/L10-check.py   (deterministic)
The C# program for Questions 6-10 is Listas/check/L10/SimdChecks (dotnet run -c Release).
"""
import random
import struct
from math import gcd, isclose


def f32(x: float) -> float:
    """Round a Python float to IEEE single precision (round to nearest even)."""
    return struct.unpack("f", struct.pack("f", x))[0]


# ---------------- Q1: H&P 4.10, vector computer vs hybrid (decimal units: 1 GB/s = 1 MB/ms)
data_mb = 200 + 100
vector_ms = data_mb / 30 + 400
assert isclose(data_mb / 30, 10.0) and isclose(vector_ms, 410.0)
gpu_mem_ms = data_mb / 150
dma_ms = data_mb / 10
assert isclose(gpu_mem_ms, 2.0) and isclose(dma_ms, 30.0)
hybrid_no_latency = 400 + gpu_mem_ms + dma_ms
hybrid_ms = hybrid_no_latency + 2 * 10            # one transfer in, one out, 10 ms latency each
assert isclose(hybrid_no_latency, 432.0) and isclose(hybrid_ms, 452.0)
kernel_flops = 0.5 * 300e6                         # 0.5 FLOP per byte accessed
assert isclose(kernel_flops, 150e6)

# ---------------- Q2: H&P 4.11 reductions
rnd = random.Random(10)
dot = [rnd.randint(-1000, 1000) for _ in range(64)]
total = sum(dot)

# (a) recurrence doubling: two 32-element halves, then 16, 8, 4, 2, 1
d = dot[:]
half = 32
while half >= 1:
    for i in range(half):
        d[i] = d[i] + d[i + half]
    half //= 2
assert d[0] == total

# the manual's loops (printed answer) do not reduce all 64 elements
m = dot[:]
for i in range(0, 32, 2):
    m[i] = m[i] + m[i + 1]
for i in range(0, 16, 4):
    m[i] = m[i] + m[i + 2]
for i in range(0, 8, 8):
    m[i] = m[i] + m[i + 4]
for i in range(0, 4, 16):
    m[i] = m[i] + m[i + 8]
for i in range(0, 2, 32):
    m[i] = m[i] + m[i + 16]
m[0] = m[0] + m[32]
manual_terms = list(range(12)) + [16, 17, 32]      # 15 of the 64 elements   # what the manual's dot[0] contains
assert m[0] == sum(dot[j] for j in manual_terms) and m[0] != total

# (b) eight partial sums with addressable registers: V1(0..7) += V1(8k..8k+7), k = 1..7
v = dot[:]
for k in range(1, 8):
    for e in range(8):
        v[e] = v[e] + v[8 * k + e]
assert sum(v[:8]) == total
assert 7 * 8 == 56                                   # element additions, = 63 - 7 left for the final 8 -> 1

# (c) sequential-addressing tree reduction, 64 "threads"
s = dot[:]
stride = 32
while stride > 0:
    for tid in range(stride):
        s[tid] += s[tid + stride]
    stride //= 2
assert s[0] == total

# ---------------- Q3: H&P 4.12 FDTD
reads, writes, flops = 10, 1, 8
bytes_per_iter = 4 * (reads + writes)
ai = flops / bytes_per_iter
assert bytes_per_iter == 44 and abs(ai - 0.1818) < 1e-4
attainable = 30 * ai
assert abs(attainable - 5.4545) < 1e-4
ridge = 85 / 30
assert abs(ridge - 2.8333) < 1e-4
assert isclose(85 / 4, 21.25)                        # the manual's (wrong) ridge point

# ---------------- Q4: H&P 4.14 dependences
# (a) write B[4i+5], read B[2i+4]: GCD test
assert gcd(4, 2) == 2 and (4 - 5) % 2 != 0           # 2 does not divide d - b = -1
writes = {4 * i + 5 for i in range(100)}
reads_b = {2 * i + 4 for i in range(100)}
assert writes.isdisjoint(reads_b)                    # brute force: no element both written and read

# (c) A[i]=A[i]+B[i]; B[i+1]=C[i]+D[i]  and the H&P transformation give identical results
def orig(A, B, C, D):
    A, B = A[:], B[:]
    for i in range(100):
        A[i] = A[i] + B[i]
        B[i + 1] = C[i] + D[i]
    return A, B

def transformed(A, B, C, D):
    A, B = A[:], B[:]
    A[0] = A[0] + B[0]
    for i in range(99):
        B[i + 1] = C[i] + D[i]
        A[i + 1] = A[i + 1] + B[i + 1]
    B[100] = C[99] + D[99]
    return A, B

A = [rnd.randint(0, 99) for _ in range(101)]
B = [rnd.randint(0, 99) for _ in range(101)]
C = [rnd.randint(0, 99) for _ in range(101)]
D = [rnd.randint(0, 99) for _ in range(101)]
assert orig(A, B, C, D) == transformed(A, B, C, D)

# (b) renamed loop computes the same final A, B, C as the original
def b_orig(A, B, C, D, c):
    A, B, C = A[:], B[:], C[:]
    for i in range(100):
        A[i] = A[i] * B[i]
        B[i] = A[i] + c
        A[i] = C[i] * c
        C[i] = D[i] * A[i]
    return A, B, C

def b_renamed(A, B, C, D, c):
    T = [0] * 100; X = [0] * 100; A2 = [0] * 100; Y = [0] * 100
    for i in range(100):
        T[i] = A[i] * B[i]
        X[i] = T[i] + c
        A2[i] = C[i] * c
        Y[i] = D[i] * A2[i]
    return A2, X, Y

assert b_orig(A[:100], B[:100], C[:100], D[:100], 3) == b_renamed(A[:100], B[:100], C[:100], D[:100], 3)

# ---------------- Q5: H&P 4.16
peak = 1.5 * 16 * 16
assert isclose(peak, 384.0)
assert isclose(peak * 12 / 1000, 4.608)              # TB/s at 12 bytes/FLOP
assert isclose(peak / 100, 3.84)                     # FLOP/byte needed at 100 GB/s
assert isclose(100 / 12, 8.333, rel_tol=1e-3)        # GFLOP/s sustainable at 12 B/FLOP

# ---------------- Q6 (original): lanes
lanes = {(w, e): w // (8 * e) for w in (128, 256, 512) for e in (1, 2, 4, 8)}
assert lanes[(128, 1)] == 16 and lanes[(256, 4)] == 8 and lanes[(256, 8)] == 4 and lanes[(512, 4)] == 16
assert lanes[(512, 1)] == 64 and lanes[(128, 8)] == 2

# ---------------- Q7 (original): accumulators = latency x throughput
assert 4 * 2 == 8                                    # vaddps: latency 4, 2 per cycle
assert 1 * 3 == 3 and min(1 * 3, 2) == 2             # vpaddd: 3 ALU ports, but 2 loads per cycle
# peak element rate: 2 loads/cycle x 8 ints
assert 2 * 8 == 16
# bandwidth bound for a DRAM-sized int sum: 20 GB/s / 4 B
assert isclose(20e9 / 4 / 1e9, 5.0)                  # 5 Gint/s
assert isclose(4.0e9 * 16 / 1e9, 64.0)               # 64 Gint/s at 4 GHz from L1

# ---------------- Q8 (original): mask, popcount, tzcnt
block = b"the quick brown fox jumps over t"
assert len(block) == 32
mask = sum(1 << i for i, ch in enumerate(block) if ch == ord("o"))
assert mask == 0x04021000
assert bin(mask).count("1") == 3
assert (mask & -mask).bit_length() - 1 == 12
assert block.index(b"o") == 12 and block.count(b"o") == 3

# ---------------- Q9 (original): float reassociation
x = [16777216.0] + [1.0] * 15
acc = 0.0
for t in x:
    acc = f32(acc + t)
assert acc == 16777216.0                             # sequential float sum
lane = [f32(x[k] + x[k + 8]) for k in range(8)]
assert lane == [16777216.0] + [2.0] * 7
h = 0.0
for t in lane:                                       # any order gives the same: all partial sums are even
    h = f32(h + t)
assert h == 16777230.0
h2 = f32(f32(f32(lane[0] + lane[4]) + f32(lane[1] + lane[5])) + f32(f32(lane[2] + lane[6]) + f32(lane[3] + lane[7])))
assert h2 == 16777230.0
assert sum(x) == 16777231.0
assert f32(16777217.0) == 16777216.0                 # 2^24 + 1 is not representable
# relative errors
assert isclose(15 / 16777231, 8.94e-7, rel_tol=1e-3) and isclose(1 / 16777231, 5.96e-8, rel_tol=1e-3)

# ---------------- Q10 (original): overrun
assert sum(range(1, 17)) == 136 and sum(range(1, 14)) == 91
assert 136 - 91 == 14 + 15 + 16
assert 13 % 8 == 5 and 13 - 8 == 5                   # overlapping last load starts at index 5

print("L10 check: all assertions passed")
