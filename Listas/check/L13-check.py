"""L13 check: reproduces every number in the key of lista-L13-os-io-async.tex.

Run: python Listas/check/L13-check.py   (deterministic)
Programs: Listas/check/L13/csapp-io/run.ps1 (CS:APP 10.1, 10.2, 10.5 in C) and
Listas/check/L13/AsyncIo (dotnet run -c Release).
"""
from math import isclose

# Q3 (MOS 4e 2.17): single- vs multithreaded file server.
cpu_ms, disk_ms, p_disk = 12, 75, 1 / 3
mean_single = cpu_ms + p_disk * disk_ms
assert isclose(mean_single, 37.0)
assert abs(1000 / mean_single - 27.03) < 0.005
assert abs(1000 / cpu_ms - 83.33) < 0.005
# 3rd-ed. numbers in the manual (15 ms, 75 ms extra -> 90 ms on a miss): 40 ms, 25 and 66 2/3 req/s
assert isclose(2 / 3 * 15 + 1 / 3 * 90, 40.0) and isclose(1000 / 15, 200 / 3)

# Q4 (MOS 4e 5.8): max interrupts per second.
words, t_word_ns = 32 + 2, 5
overhead_ns = 2 * words * t_word_ns          # push on entry, pop on return
assert overhead_ns == 340
assert abs(1e9 / overhead_ns - 2.94e6) < 0.01e6
assert isclose(1e9 / (2 * words * 10), 1e9 / 680)   # manual's 3rd-ed. 10 ns word: ~1.47 million
assert abs(1e9 / 680 - 1.47e6) < 0.01e6

# Q5 (MOS 4e 5.12): interrupt-driven printer.
chars_per_min = 50 * 80 * 6
assert chars_per_min == 24_000
chars_per_s = chars_per_min / 60
assert isclose(chars_per_s, 400)
cpu_frac = chars_per_s * 50e-6
assert isclose(cpu_frac, 0.02)

# Q6 (MOS 4e 5.15): user-to-user throughput over a 10 Mbit/s LAN.
pkt = 1024
copy_ms = 4 * pkt * 1e-3                      # user->kernel, kernel->controller, controller->kernel, kernel->user at 1 us/byte
assert isclose(copy_ms, 4.096)
tx_ms = pkt * 8 / 10e6 * 1e3
assert isclose(tx_ms, 0.8192)
intr_ms = 2 * 1.0                             # receiver's arrival interrupt + sender's acknowledgement interrupt
total_ms = copy_ms + tx_ms + intr_ms + 0.001  # + 1 us for the last bit to land
assert abs(total_ms - 6.9162) < 1e-9
rate = pkt / (total_ms * 1e-3)
assert abs(rate - 148_058) < 1
assert abs(rate * 8 / 10e6 - 0.1184) < 1e-4
one_intr = pkt / ((copy_ms + tx_ms + 1.0 + 0.001) * 1e-3)
assert abs(one_intr - 173_084) < 1
assert abs(1024 / 6.93e-3 - 147_763) < 1      # the 3rd-ed. manual's rounded figure

# Q9 (original): thread-pool starvation, Little's law and injection.
W = 0.050                                     # s a request blocks a pool thread in .Result
min_threads = 12
inject_per_s = 2                              # one thread every 0.5 s while starved (given in the statement)
for lam, need in ((200, 10), (600, 30)):
    assert isclose(lam * W, need)
assert isclose(min_threads / W, 240)          # max throughput with 12 blocked-style threads
ramp_s = (30 - min_threads) / inject_per_s
assert isclose(ramp_s, 9.0)
# capacity c(t) = (12 + 2t)/W = 240 + 40 t; backlog = integral_0^9 (600 - c(t)) dt
backlog = 360 * 9 - 40 * 9**2 / 2
assert isclose(backlog, 1620)
assert isclose(backlog / 600, 2.7)            # seconds of extra queueing it represents at 600 req/s

print("L13 check: all assertions passed")
