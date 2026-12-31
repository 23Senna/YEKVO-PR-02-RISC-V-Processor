# %% [markdown]
# # NB10-001 Load/Store Semantic Matrix
# **Predict:** byte at every offset, halfword at 0 and 2, word at 0. Everything else is misaligned.
# %%
import sys, csv; sys.path.insert(0, "../model")
from memory_model import *
W0, V = 0x807F80FF, 0xA1B2C3D4; rows = []
for n, k in [(v[0], v[1]) for v in LOADS.values()] + [(v[0], v[1]) for v in STORES.values()]:
    for o in range(4):
        m = MemCore([W0]); m.f.write(1, 5, 0); m.f.write(1, 6, V); q = m.step(lx(n, 10, o, 5) if n[0] == "L" else sx(n, 6, o, 5))
        ok = q["status"][0]; rows.append((n, o, "accepted" if ok else "misaligned", q["read"], q["write"], f"{q['load']:08X}" if q["read"] else "-", f"{q['wdata']:08X}" if q["write"] else "-", f"{q['wstrb']:04b}" if q["write"] else "-", f"{m.m.word(0):08X}")); assert bool(ok) == (o % k == 0)
print(f"memory word {W0:08X}, rs2 {V:08X}"); print("instr offset status      read write rd        wdata     strobes memory after"); [print(f"{q[0]:6}{q[1]:<6} {q[2]:11} {q[3]:<4} {q[4]:<5} {q[5]:9} {q[6]:9} {q[7]:7} {q[8]}") for q in rows]
with open("../../evidence/CH10/nb10_001_access_matrix.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["instruction", "offset", "status", "read", "write", "rd_value", "write_data", "strobes", "memory_word_after"]); c.writerows(rows)
print(sum(q[2] == "accepted" for q in rows), "accepted,", sum(q[2] != "accepted" for q in rows), "misaligned")
