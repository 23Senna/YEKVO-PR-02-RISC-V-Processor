# %% [markdown]
# # NB10-003 Byte-Lane Explorer
# Memory word A1B2C3D4, rs2 = 11223344.
# %%
import sys, csv; sys.path.insert(0, "../model")
from memory_model import *
W0, V = 0xA1B2C3D4, 0x11223344; rows = []
print("offset   3  2  1  0"); print("byte    ", *[f"{W0 // 256 ** i % 256:02X}" for i in (3, 2, 1, 0)])
for n, k in ((v[0], v[1]) for v in LOADS.values()):
    for o in range(4): print(f"{n:3} offset {o}: rejected, misaligned") if o % k else print(f"{n:3} offset {o}:", " ".join(f"{W0 // 256 ** i % 256:02X}" if o <= i < o + k else ".." for i in (3, 2, 1, 0)), "->", f"{extend(ByteMemory([W0]).read(o, k), n in ('LB', 'LH', 'LW')):08X}")
for n, k in STORES.values():
    for o in range(0, 4, k): d, s = lanes(o, V, k); m = ByteMemory([W0]); m.write(o, V, k); rows.append((n, o, f"{d:08X}", f"{s:04b}", f"{W0:08X}", f"{m.word(0):08X}")); print(f"{n} offset {o}: data {d:08X} strobes {s:04b}: {W0:08X} -> {m.word(0):08X}"); assert all((m.b[i] == W0 // 256 ** i % 256) != (o <= i < o + k) for i in range(4))
print("SH offsets 1 and 3, SW offsets 1, 2 and 3: rejected, misaligned")
with open("../../evidence/CH10/nb10_003_lanes.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["instruction", "offset", "write_data", "strobes", "memory_before", "memory_after"]); c.writerows(rows)
