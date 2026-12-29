# %% [markdown]
# # ISA5-001 and ISA5-003
# %%
import sys; sys.path[:0] = ["../model", "../../CH04/model"]
from regfile_model import RegFile
from alu_model import alu, OPS
for a, b in ((1, 2), (5, 12), (0, 31), (10, 10)): print(f"rs1=x{a} -> {a:05b}   rs2=x{b} -> {b:05b}")
# %%
f = RegFile(); [f.write(1, i, d) for i, d in ((5, 7), (12, 11))]; got = []
for op, rd, a, b in ((0, 7, 5, 12), (1, 8, 7, 5), (4, 9, 8, 8), (0, 0, 5, 12), (0, 6, 0, 7)):
    p, q = f.read_pair(a, b); v = alu(op, p, q)["result"]; f.write(1, rd, v); got.append(v); print(f"{OPS[op]:3} rs1=x{a}({p}) rs2=x{b}({q}) result={v} rd=x{rd} -> x{rd} now {f.read(rd)}")
assert got == [18, 11, 0, 18, 18] and f.read(0) == 0
