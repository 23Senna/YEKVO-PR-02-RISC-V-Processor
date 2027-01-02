# %% [markdown]
# # NB16-003 Redirect-versus-Stall Explorer
# lw x5; beq x5,x0,+12; two wrong-path writes; addi x7. The branch first waits for the load, then it redirects.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs16 import *
p = make16(ISA16["ISA16-005b"]); im, rows = p[0], p[4]; w = simulate16(im, rows); z = lambda t: "-" if t is None else text(im[rows[t]["pc"] if t >= 0 else address(t)]).split()[0] + ("" if t >= 0 else " (wrong)"); out = []
for i, c in enumerate(w[:-1], 1): out.append((i, *map(z, c["stages"]), "stall" if c["stall"] else "redirect" if c["redirect"] else "")); print(f"{i:2}", *(f"{x:13}" for x in out[-1][1:]))
with open("../../evidence/CH16/nb16_003_wait.csv", "w", newline="") as f: q = csv.writer(f, lineterminator="\n"); q.writerow(["cycle", "IF", "ID", "EX", "MEM", "WB", "event"]); q.writerows(out)
assert [o[0] for o in out if o[6] == "stall"] == [3] and [o[0] for o in out if o[6] == "redirect"] == [5]
# %% [markdown]
# No redirect before cycle 5, because the branch gets x5 only from MEM/WB. Can a stall and a redirect from EX happen in the same cycle?
# %%
S = suites16(); W = [c for k in S for e in S[k].values() for c in simulate16(e[0], e[4], e[5])]; a, b, c = sum(x["redirect"] and x["stall"] for x in W), sum(x["stop"] and x["stall"] for x in W), len(W); print(f"{c} cycles: stall with redirect {a}, stall with stop {b}"); assert a == 0 < b
# %% [markdown]
# Never: EX holds either a load (stall) or a branch (redirect). But a stop from MEM and a stall can meet. This case tests the priority.
# One defect: the stall wins over the removal.
# %%
e = S["campaign"]["stop_wait"]; print(*(text(x) for x in e[0].values()), sep="; "); f = first_failures16(e, DEFECTS16[6]); show = lambda q: f"cycle {q[0] + 1}, {q[1]}, {q[2]}: expected {q[3]}, actual {q[4]}"; print("first difference:  ", show(f["schedule"])); print("first wrong commit:", show(f["architecture"])); assert not first_failures16(e, None)
g = simulate16(e[0], e[4]); print("correct:", *(("-" if t is None else "ok" if t >= 0 else "wrong") for t in g[5]["stages"]), "in cycle 6 (IF ID EX MEM WB)"); assert f["schedule"] == (5, "ID", "valid", 0, 1)
# %% [markdown]
# The waiting instruction stays in ID after the stop, although it is younger than the stopped instruction. The PC is right at this moment. Only the valid bit of ID is wrong. Error kind: state update.
# %%
import subprocess; r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "../model"], capture_output=True, text=True); print(r.stdout.strip().splitlines()[-1].split(" in ")[0]); assert r.returncode == 0
