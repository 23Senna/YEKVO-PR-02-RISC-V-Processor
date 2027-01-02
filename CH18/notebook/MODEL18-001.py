# %% [markdown]
# # MODEL18-001 Address-Ownership Oracle
# The ledger gives base and size of each region. The oracle compares intervals. The RTL compares upper address bits. Both must name the same owner.
# Prediction: 100003FF is RAM, 10000400 has no owner, 2000000F is UART, 20000010 has no owner, A0000000 has no owner.
# %%
import sys; from pathlib import Path
R = Path("../..").resolve(); sys.path.insert(0, str(R / "CH18/model"))
from address_oracle import *
print("problems:", problems(MAP) or "none")
for a, b in gaps(MAP): print(f"gap {a:08X} to {b:08X}")
for a, want in ((0x100003FF, "RAM"), (0x10000400, None), (0x2000000F, "UART"), (0x20000010, None), (0xA0000000, None)): print(f"{a:08X} {data_owner(a) or 'none'}"); assert data_owner(a) == want
# %% [markdown]
# A ledger with an overlap must be refused.
# %%
bad = [("ROM", 0, 0x400), ("RAM", 0x10000000, 0x10000400), ("UART", 0x20000000, 16)]; print(problems(bad)); assert len(problems(bad)) == 1
# %% [markdown]
# Comparison with the RTL decoder (result of the clean run and of the decoder defects).
# %%
n = len(open(R / "evidence/CH18/vectors/decode.txt").readlines()); L = [q for q in csv.DictReader(open(R / "evidence/CH18/results.csv")) if q["exercise"] == "MODEL18-001 Decoder"]; D = [q for q in csv.DictReader(open(R / "evidence/CH18/defects.csv")) if q["exercise"] == "MODEL18-001 Decoder"]
print(n, "cases"); [print(q["check"], q["result"]) for q in L]; [print(q["defect"] + ":", q["verdict"]) for q in D]
assert L and all(q["result"] == "PASS" for q in L) and len(D) == 6 and all(q["verdict"] == "DETECTED" for q in D)
