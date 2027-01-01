# %% [markdown]
# # NB14-001 Pipeline Space-Time Explorer
# The schedule model moves instruction numbers through five stages. It knows no values.
# %%
import sys, csv; sys.path.insert(0, "../model")
from pipe_schedule import *
def show(rows): print("cycle " + "".join(f"{s:>5}" for s in STAGES)); [print(f"{r[0]:>5} " + "".join(f"{x:>5}" for x in r[1:])) for r in table(rows)]
out = []
for n in (1, 2, 5, 20):
    o = occupancy(list(range(n))); c = commit_cycles(o); full = sum(None not in r for r in o); out.append((n, len(o), f"{len(o) / n:.2f}", c[0][0] + 1, full)); assert len(o) == n + 4
    if n <= 5: print(n, "instructions"); show(o)
print("20 instructions, first 6 and last 5 cycles"); t = occupancy(list(range(20))); show(t[:6]); print("  ..."); show(t[-5:])
# %%
print(*(f"{n} instructions: {c} cycles, CPI {p}, first commit in cycle {f}, {u} cycles with five instructions" for n, c, p, f, u in out), sep="\n")
with open("../../evidence/CH14/nb14_001_cycles.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["instructions", "cycles", "cpi", "first_commit_cycle", "cycles_with_five"]); w.writerows(out)
# %% [markdown]
# Empty slots: 5 instructions with two empty slots after the second one.
# %%
o = occupancy([0, 1, None, None, 2, 3, 4]); show(o); print("commit cycles", [(f"I{t}", c + 1) for c, t in commit_cycles(o)]); assert [t for _, t in commit_cycles(o)] == [0, 1, 2, 3, 4] and len(o) == 11
# %% [markdown]
# Latency: each instruction needs 5 cycles, always. Throughput: in the steady state one instruction commits per cycle. Empty slots change the distance between commits, not the order and not the meaning of the instructions.
