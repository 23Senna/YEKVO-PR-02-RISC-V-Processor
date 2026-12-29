# %% [markdown]
# # ISA4-002 to ISA4-004
# **Predict:** SLT = 1, SLTU = 0; shift amount 1; trace 12, 10, FFFFFFF5, 0.
# %%
import sys; sys.path.insert(0, "../model")
from alu_model import *
print("SLT", alu(8, 0xFFFFFFFF, 1)["result"], "SLTU", alu(9, 0xFFFFFFFF, 1)["result"])
b = 0x12345621; print("shift amount", b % 32)
for a in (0x80000001, 0x0000000F): print(f"A={a:08X}", {OPS[o]: f"{alu(o, a, b)['result']:08X}" for o in (5, 6, 7)})
# %%
p, t = 5, []
for op, b in ((0, 7), (1, 2), (4, 0xFFFFFFFF), (9, 0x10)): m = alu(op, p, b); print(f"{OPS[op]:4} A={p:08X} B={b:08X} -> {m['result']:08X} zero={m['zero']} negative={m['negative']} carry={m['carry']} overflow={m['overflow']} illegal={m['illegal']}"); p = m["result"]; t.append(p)
assert t == [12, 10, 0xFFFFFFF5, 0]
