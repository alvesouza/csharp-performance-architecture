"""Reproduce the numbers in the L03 answer key (lista-L03-machine-code-jit.tex). Run: python L03-check.py"""
# Q1 CS:APP PP 3.1: memory and registers
M = {0x100: 0xFF, 0x104: 0xAB, 0x108: 0x13, 0x10C: 0x11}
rax, rcx, rdx = 0x100, 0x1, 0x3
ops = {"%rax": rax, "0x104": M[0x104], "$0x108": 0x108, "(%rax)": M[rax], "4(%rax)": M[rax + 4],
       "9(%rax,%rdx)": M[9 + rax + rdx], "260(%rcx,%rdx)": M[260 + rcx + rdx], "0xFC(,%rcx,4)": M[0xFC + 4 * rcx],
       "(%rax,%rdx,4)": M[rax + 4 * rdx]}
assert ops == {"%rax": 0x100, "0x104": 0xAB, "$0x108": 0x108, "(%rax)": 0xFF, "4(%rax)": 0xAB,
               "9(%rax,%rdx)": 0x11, "260(%rcx,%rdx)": 0x13, "0xFC(,%rcx,4)": 0xFF, "(%rax,%rdx,4)": 0x11}
# Q3 PP 3.6 formulas, checked numerically for p = 5, q = 11
p, q = 5, 11
assert [9 + q, q + p, q + 3 * p, 2 + p + 7 * p, 0xE + 3 * q, 6 + p + 7 * q] == [20, 16, 26, 42, 47, 88]
# Q5 PP 3.37: short = 2 bytes; P[i*6-5] at xP + 2*(6i-5) = xP + 12i - 10 = xP - 10 + 4*(3i)
for i in range(-5, 6):
    assert 2 * (6 * i - 5) == 12 * i - 10 == -10 + 4 * (i + 2 * i)
    assert 2 * (3 + i) == 6 + 2 * i and 2 * (i + 2) == 4 + 2 * i
# Q4 PP 3.33: return value 6 = sizeof(int) + sizeof(short)
assert 4 + 2 == 6
# Q6 Windows x64: 5th argument at [rsp+0x28] at entry = 8 (return address) + 32 (shadow space)
assert 8 + 32 == 0x28
print("L03: all checks passed")
