# %% [markdown]
# # NB6-001 Field Explorer
# **Predict:** changing one field changes only that extracted value.
# %%
import sys, csv; sys.path.insert(0, "../model")
from rv32i import *
T = [("R add", 0x00C283B3), ("R sub", 0x40C283B3), ("R add", 0x003100B3), ("I addi", 0xFFF30293), ("I addi", 0x7FF00293), ("I lw", 0x00012083), ("S sw", 0x00C2A423), ("S sw", 0x00112223), ("B beq", 0x00C28863), ("U lui", 0x123453B7), ("J jal", 0x001000EF), ("I nop", 0x00000013)]
rows = [dict(example=n, word=f"0x{w:08X}", binary=f"{w:032b}", **fields(w)) for n, w in T]
with open("../../evidence/CH06/nb6_001_fields.csv", "w", newline="") as f: c = csv.DictWriter(f, rows[0], lineterminator="\n"); c.writeheader(); c.writerows(rows)
for r in rows: print(r["example"].ljust(7), r["word"], r["binary"], *(f"{k}={r[k]}" for k in ("opcode","rd","funct3","rs1","rs2","funct7")))
# %%
ref = dict(f3=0, f7=0, rd=7, rs1=5, rs2=12); name = dict(f3="funct3", f7="funct7", rd="rd", rs1="rs1", rs2="rs2"); a = fields(enc_r(**ref))
for k, v in dict(f3=7, f7=32, rd=8, rs1=6, rs2=13).items():
    c = fields(enc_r(**{**ref, k: v})); d = [x for x in a if a[x] != c[x]]; print("changed", name[k], "-> fields that differ:", d); assert d == [name[k]]
