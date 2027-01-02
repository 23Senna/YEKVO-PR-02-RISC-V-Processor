# %% [markdown]
# # NB15-002 Availability and Forwarding Schedule Model
# For each producer class and distance: where does the reader get its value, and how long does it wait?
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs15 import *
M_ = matrix(); T = {}
for n, p in M_.items():
    a, rest = n.split("_", 1); c, d = rest.rsplit("_", 1); w = simulate(*p[4:6]); i = 1 + int(d); e = next(x for x in w if x["stages"][2] == i); k = [z[0] for z in e["ex"] if z[1] == 1]; T.setdefault((a, int(d)), set()).add((k[0] if k else RF, sum(x["stall"] for x in w)))
rows = []
for a in PRODUCERS:
    r = [T[a, d] for d in (1, 2, 3, 4)]; assert all(len(x) == 1 for x in r); q = [next(iter(x)) for x in r]; rows.append((a, *(f"{s}{', 1 stall' if z else ''}" for s, z in q))); print(f"{a:6}", *(f"{x:16}" for x in rows[-1][1:]))
with open("../../evidence/CH15/nb15_002_availability.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["producer", "distance_1", "distance_2", "distance_3", "distance_4"]); w.writerows(rows)
# %% [markdown]
# The answer is the same for all 11 readers of each producer. Only the class of the producer and the distance matter.
# A model without forwarding shows how many cycles forwarding saves: every reader waits until its producer has written (distance 4).
# %%
for n, src in {"ISA15-001": ISA["ISA15-001"], "ISA15-003": ISA["ISA15-003"]}.items(): p = make(src); a = issue(p[4])[-1] + 5; b = len(simulate(*p[4:6])) - 1; print(f"{n}: {a} cycles without forwarding, {b} with forwarding, same results"); assert b < a
