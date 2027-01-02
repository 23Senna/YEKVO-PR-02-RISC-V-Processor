# %% [markdown]
# # NB15-004 Stall/Bubble Token Accounting
# lw x5; addi x6,x5,1; add x7,x5,x6. Every instruction must appear exactly once in WB.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs15 import *
p = make(ISA["ISA15-003"]); w = simulate(*p[4:6]); N = ["lw", "addi", "add"]; z = lambda t: "-" if t is None else N[t]; out = []
for i, c in enumerate(w[:-1], 1): out.append((i, *map(z, c["stages"]), "yes" if c["stall"] else "")); print(f"{i:2}", *(f"{x:5}" for x in out[-1][1:]))
with open("../../evidence/CH15/nb15_004_stall.csv", "w", newline="") as f: q = csv.writer(f, lineterminator="\n"); q.writerow(["cycle", "IF", "ID", "EX", "MEM", "WB", "stall"]); q.writerows(out)
assert [o[2] for o in out].count("addi") == 2 and [o[1] for o in out].count("add") == 2 and [o[3] for o in out].count("addi") == 1
# %% [markdown]
# In cycle 3 addi waits in ID and add waits in IF. In cycle 4 they are still there, and EX has an empty slot. One stall = one empty slot = one more cycle.
# %%
def account(rows, slots):
    w = simulate(rows, slots); n = len(rows); wb = [c["stages"][4] for c in w if c["stages"][4] is not None]; ex = [c["stages"][2] for c in w if c["stages"][2] is not None]; st = sum(c["stall"] for c in w); gap = slots[-1] + 1 - n; return wb == ex == list(range(n)), len(w) - 1 == n + 4 + st + gap, st
B = [account(*make(*dependent_program(s)[:3])[4:6]) for s in range(500)]; print("500 random programs: no instruction lost, doubled or reordered:", all(a for a, _, _ in B), "; cycles = instructions + 4 + stalls + slots after PC changes:", all(b for _, b, _ in B), "; stalls:", sum(s for *_, s in B)); assert all(a and b for a, b, _ in B)
# %% [markdown]
# Two defects in the model, and how the accounting shows them.
# %%
for d in (DEFECTS[3], DEFECTS[4]): r = [q for _, q, _ in HazardPipe(p[0], State(0, R1, MEM0), d).run([True] * 3) if q]; print(f"{d}: commits {[text(q['instruction']) for q in r]}"); assert [q["pc"] for q in r] != [0, 4, 8] or r[1]["rd_data"] != p[4][1]["rd_data"]
# %%
import subprocess; r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "../model"], capture_output=True, text=True); print(r.stdout.strip().splitlines()[-1].split(" in ")[0]); assert r.returncode == 0
