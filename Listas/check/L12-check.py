"""L12 check: model-checks the claims and reproduces the numbers in the key of lista-L12-lock-free.tex.

Run: python Listas/check/L12-check.py   (deterministic; exhaustive interleavings, sequential consistency)
The C# program for Questions 8-11 is Listas/check/L12/LockFree (dotnet run -c Release).
"""
from functools import lru_cache

# ---------------------------------------------------------------- Q1 (CS:APP PP 12.15)
# Each thread: P(s); V(s); P(t); V(t). s = 1, t = 0. State: (pc1, pc2, s, t).
OPS = [("P", "s"), ("V", "s"), ("P", "t"), ("V", "t")]


def step(state, who):
    pcs, sem = list(state[:2]), {"s": state[2], "t": state[3]}
    pc = pcs[who]
    if pc == 4:
        return None
    op, name = OPS[pc]
    if op == "P":
        if sem[name] == 0:
            return None                      # blocked
        sem[name] -= 1
    else:
        sem[name] += 1
    pcs[who] += 1
    return (pcs[0], pcs[1], sem["s"], sem["t"])


def explore(s0, t0):
    """Return (set of terminal states, whether every terminal state is a deadlock)."""
    seen, stack, terminal = set(), [(0, 0, s0, t0)], set()
    while stack:
        st = stack.pop()
        if st in seen:
            continue
        seen.add(st)
        succ = [n for n in (step(st, 0), step(st, 1)) if n is not None]
        if not succ:
            terminal.add(st)
        stack.extend(succ)
    return terminal


term = explore(1, 0)
assert term == {(2, 2, 1, 0)}                 # both threads stuck at P(t): always deadlocks
term = explore(1, 1)
assert term == {(4, 4, 1, 1)}                 # with t = 1 every trajectory finishes

# ---------------------------------------------------------------- Q3 (MOS 2.24): Peterson under SC
# Program counter per process: 0 interested=T, 1 turn=me, 2 test loop, 3 critical, 4 leave (interested=F) -> 0.
def peterson_states():
    start = (0, 0, 0, False, False)           # pc0, pc1, turn, int0, int1
    seen, stack = set(), [start]
    while stack:
        st = stack.pop()
        if st in seen:
            continue
        seen.add(st)
        for p in (0, 1):
            pc = list(st[:2]); turn = st[2]; it = [st[3], st[4]]
            o = 1 - p
            if pc[p] == 0:
                it[p] = True; pc[p] = 1
            elif pc[p] == 1:
                turn = p; pc[p] = 2
            elif pc[p] == 2:
                if turn == p and it[o]:
                    continue                  # spins (no state change)
                pc[p] = 3
            elif pc[p] == 3:
                pc[p] = 4
            else:
                it[p] = False; pc[p] = 0
            stack.append((pc[0], pc[1], turn, it[0], it[1]))
    return seen


states = peterson_states()
assert not any(s[0] == 3 and s[1] == 3 for s in states)        # mutual exclusion
assert any(s[0] == 3 for s in states) and any(s[1] == 3 for s in states)
# Nonpreemptive failure: P0 in its critical region, P1 scheduled and spinning, never yields.
hang = (3, 2, 1, True, True)
assert hang in states                                           # reachable state where P1 must spin

# ---------------------------------------------------------------- Q4 (MOS 2.30): turn variable, both set turn to own id
def mos230_states():
    seen, stack = set(), [(0, 0, 0)]                            # pc0, pc1, turn; pc: 0 wait, 1 CS, 2 exit
    while stack:
        st = stack.pop()
        if st in seen:
            continue
        seen.add(st)
        for p in (0, 1):
            pc = list(st[:2]); turn = st[2]
            if pc[p] == 0:
                if turn != p:
                    continue
                pc[p] = 1
            elif pc[p] == 1:
                pc[p] = 2
            else:
                turn = p; pc[p] = 0                             # "turn = 0" for P0, "turn = 1" for P1
            stack.append((pc[0], pc[1], turn))
    return seen


s230 = mos230_states()
assert not any(s[0] == 1 and s[1] == 1 for s in s230)           # mutual exclusion holds
assert not any(s[1] == 1 for s in s230)                         # P1 never enters with turn = 0 initially
assert all(s[2] == 0 for s in s230)                             # turn never changes

# ---------------------------------------------------------------- Q9 (ABA): versions and the corrupted stack
ver = 0
for _ in range(3):
    ver += 1                                                    # three pushes
seen_ver = ver
ver += 3                                                        # pop, pop, push by thread 2
assert (seen_ver, ver) == (3, 6)
# plain-index interleaving: stack 0->1->2; T2 pops 0 and 1, pushes 0 (0->2); T1's CAS installs 1.
nxt = {0: 1, 1: 2, 2: -1}
nxt[0] = 2                                                      # after pop 0, pop 1, push 0: head 0, next[0] = 2
head = 1                                                        # T1's stale CAS(head: 0 -> 1)
chain = []
while head != -1:
    chain.append(head); head = nxt[head]
assert chain == [1, 2]                                          # node 0 lost, node 1 (owned by T2) back on the stack
# 32-bit version tag wraps after 2**32 operations by other threads during one delay
assert 2**32 == 4_294_967_296

# ---------------------------------------------------------------- Q10 (SPSC ring): index arithmetic
cap = 1024
mask = cap - 1
assert (1_000_000 & mask) == 1_000_000 % cap == 576
assert (2**63 - 1) / (1e9 * 3600 * 24 * 365) > 292              # years to wrap a long at 1e9 ops/s
# full test: tail - head == capacity
head_i, tail_i = 5, 5 + cap
assert tail_i - head_i == cap and (tail_i & mask) == (head_i & mask)

print("L12 check: all assertions passed")
