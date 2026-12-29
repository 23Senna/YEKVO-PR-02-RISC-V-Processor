# %% [markdown]
# # NB6-003 Arithmetic Oracle
# **Predict:** of 1,024 OP combinations 10 are legal. For OP-IMM, 6 x 128 + 3 = 771 are legal.
# %%
import sys; sys.path.insert(0, "../model")
from rv32i import *
N = "ADD SUB AND OR XOR SLL SRL SRA SLT SLTU".split()
for o, n in ((OP, "OP"), (OP_IMM, "OP-IMM")):
    A = [(f3, f7, *arithmetic(o, f3, f7)) for f3 in range(8) for f7 in range(128)]; print(n, "legal", sum(a[4] for a in A), "illegal", sum(a[5] for a in A)); assert all(a[4] + a[5] == 1 for a in A)
print("funct3 funct7   OP     OP-IMM")
for f3 in range(8):
    for f7 in (0, 32, 1): x, y = arithmetic(OP, f3, f7), arithmetic(OP_IMM, f3, f7); print(f"{f3:03b}    {f7:07b}  {N[x[0]] if x[2] else 'illegal':8}{N[y[0]] if y[2] else 'illegal'}")
print("other families:", {k: arithmetic(v, 0, 0) for k, v in FAMILY.items() if k not in ("OP", "OP_IMM")})
print("oracle CSV rows:", sum(1 for _ in open("../../evidence/CH06/vectors/arithmetic_oracle.csv")) - 1)
