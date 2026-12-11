"""Reproduce every number in the L02 answer key (lista-L02-data-representation.tex). Run: python L02-check.py"""
import struct
from fractions import Fraction as F

def b2u(bits): return int(bits, 2)
def b2t(bits): w = len(bits); v = int(bits, 2); return v - (1 << w) if bits[0] == '1' else v

# Q1 PP 2.17 (w = 4)
tab = {0xA: (10, -6), 0x1: (1, 1), 0xB: (11, -5), 0x2: (2, 2), 0x7: (7, 7), 0xC: (12, -4)}
for h, (u, t) in tab.items():
    b = format(h, '04b'); assert (b2u(b), b2t(b)) == (u, t), h

# Q2 PP 2.29 (w = 5): integer sum, truncated two's-complement sum, case of Eq. 2.13 / Fig. 2.24
def case(z, w=5):
    if z < -(1 << (w - 1)): return 1
    if z < 0: return 2
    if z < (1 << (w - 1)): return 3
    return 4
rows = [("10100", "10001", -12, -15, -27, 5, "00101", 1), ("11000", "11000", -8, -8, -16, -16, "10000", 2),
        ("10111", "01000", -9, 8, -1, -1, "11111", 2), ("00010", "00101", 2, 5, 7, 7, "00111", 3),
        ("01100", "00100", 12, 4, 16, -16, "10000", 4)]
for xb, yb, x, y, z, s, sb, c in rows:
    assert (b2t(xb), b2t(yb)) == (x, y) and x + y == z
    raw = (b2u(xb) + b2u(yb)); assert format(raw, '06b')[-5:] == sb and b2t(sb) == s and case(z) == c

# Q3 PP 2.42 div16 (Python >> is arithmetic; // rounds down, C rounds toward 0)
def div16(x): return (x + ((x >> 31) & 0xF)) >> 4
def cdiv(a, b): q = abs(a) // abs(b); return q if (a >= 0) == (b > 0) else -q
for x in list(range(-5000, 5000)) + [-2**31, 2**31 - 1]:
    assert div16(x) == cdiv(x, 16)

# Q4 PP 2.44 C: 65535^2 wraps to -131071
v = (65535 * 65535) % 2**32; assert v - 2**32 == -131071

# Q5 PP 2.46 Patriot
x = F(int("00011001100110011001100", 2), 2**23)
err = F(1, 10) - x
assert err == F(1, 10) / 2**20               # 0.1 - x = 0.1 * 2^-20
assert abs(float(err) - 9.537e-8) < 1e-10
ticks = 100 * 3600 * 10
assert abs(float(err * ticks) - 0.343) < 1e-3
assert abs(float(err * ticks) * 2000 - 687) < 1
# binary of 0.1 - x: 2^-20 * 0.000110011... -> first 1 at bit 24 after the point
bits = ''.join(str(int((err * 2**k) % 2)) for k in range(1, 40))
assert bits.index('1') == 23 and bits[23:31] == "11001100"

# Q10 IEEE -6.5f
assert struct.unpack('>I', struct.pack('>f', -6.5))[0] == 0xC0D00000
assert (1, 129, 0x500000) == (1, (0xC0D00000 >> 23) & 0xFF, 0xC0D00000 & 0x7FFFFF)
print("L02: all checks passed")
