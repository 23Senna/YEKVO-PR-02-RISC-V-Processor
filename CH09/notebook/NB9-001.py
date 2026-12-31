# %% [markdown]
# # NB9-001 Instruction-to-Control Table
# Legality comes from the RV32I text. Selector codes come from the Chapter 4, 6 and 8 project tables.
# **Predict:** seven supported classes, four deferred classes, everything else illegal.
# %%
import sys, csv; sys.path.insert(0, "../model")
from control_oracle import *
W = [("OP", 0x00C283B3, "RV32I register-register"), ("OP-IMM", 0x00C28393, "RV32I register-immediate"), ("LUI", 0x12345537, "RV32I U-type"), ("AUIPC", 0x12345517, "RV32I U-type"), ("JAL", 0x020000EF, "RV32I unconditional jump"), ("JALR", 0x008280E7, "RV32I unconditional jump"), ("BRANCH", 0x00C28863, "RV32I conditional branch"),
     ("LOAD", 0x00C2A503, "RV32I load"), ("STORE", 0x00C2A823, "RV32I store"), ("MISC-MEM", 0x0FF0000F, "RV32I memory ordering"), ("SYSTEM", 0x73, "RV32I environment call"), ("OP, funct7 0000001", 0x02C283B3, "Not in RV32I"), ("JALR, funct3 001", 0x008290E7, "Not in RV32I"), ("BRANCH, funct3 010", 0x00C2A863, "Not in RV32I"), ("opcode 0001011", 0x0000000B, "Not in RV32I base")]
rows = []
for n, w, src in W: c = decode(w); s = [k for k in ("supported", "deferred", "illegal") if c[k]]; assert len(s) == 1; rows.append((n, f"{w:08X}", *(c[k] for k in FIELDS[:9]), s[0], src))
print(f"{'class':20} word      " + " ".join(FIELDS[:9]) + " status"); [print(f"{q[0]:20} {q[1]}  " + "  ".join(f"{v:4}" for v in q[2:11]), q[11]) for q in rows]
with open("../../evidence/CH09/nb9_001_control_table.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["class", "word", *FIELDS[:9], "status", "source"]); c.writerows(rows)
# %%
assert all(q[2] < 5 and q[3] < 10 and q[4] < 2 and q[5] < 2 and q[6] < 3 and q[7] in (0, 1) and sum(q[8:11]) <= 1 for q in rows) and all(q[7] == 0 for q in rows if q[11] != "supported"); print("status exclusive, field ranges legal, no write for deferred or illegal. PASS")
