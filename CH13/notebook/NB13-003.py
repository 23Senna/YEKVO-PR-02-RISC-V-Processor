# %% [markdown]
# # NB13-003 Cycle Count and CPI Explorer
# Cycles per class are measured in the RTL (4, or 5 for memory). The instruction mix of the random programs is counted. **All clock periods are assumptions.**
# %%
import sys, csv; sys.path.insert(0, "../model")
from phase_model import *; from programs13 import *
cpi = lambda mem: 4 * (1 - mem) + 5 * mem
T = table(); mix = {}
for n in ("A", "B", "C"): mix[f"Program {n}"] = T[n][3]
mix["400 random programs"] = [q for i in range(400) for q in random_case(SEED + i)[3] if q["status"] == "supported"]
rows = [(n, "counted", sum(CLASS[q["name"]] in ("LOAD", "STORE") for q in r) / len(r)) for n, r in mix.items()] + [("Book example, 30 % memory", "assumed", .3), ("60 % memory", "assumed", .6)]
out = []
for n, src, f in rows: k = cpi(f); out.append((n, src, f"{100 * f:.1f}", f"{k:.2f}", *(f"{k * r:.2f}" for r in (.20, .23, .30)), f"{1 / k:.3f}")); print(f"{n:28}{src:9} memory {100 * f:5.1f} %  CPI {k:.2f}  time ratio at clock ratio 0.20 / 0.23 / 0.30: {out[-1][4]} {out[-1][5]} {out[-1][6]}  equal at {out[-1][7]}")
assert abs(cpi(.3) - 4.3) < 1e-9 and abs(float(out[1][3]) - 4.67) < 1e-9
with open("../../evidence/CH13/nb13_003_cpi.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["mix", "source", "memory_percent", "cpi", "ratio_020", "ratio_023", "ratio_030", "equal_at"]); c.writerows(out)
# %% [markdown]
# Time ratio = CPI x (multi-cycle period / single-cycle period). Below 1 the multi-cycle core would be faster. At clock ratio 0.23 the result depends on the mix.
# %%
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams["font.family"] = "Liberation Serif"
x = [.15 + .005 * i for i in range(41)]; fig, ax = plt.subplots(figsize=(6, 3))
for f, st in ((0, "-"), (.3, "--"), (.6, ":")): ax.plot(x, [cpi(f) * r for r in x], "k" + st, label=f"{100 * f:.0f} % load and store, CPI {cpi(f):.1f}")
ax.axhline(1, color="k", lw=.6); ax.set_xlabel("assumed clock period, multi-cycle / single-cycle"); ax.set_ylabel("time, multi-cycle / single-cycle"); ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False); fig.savefig("../../evidence/CH13/captures/nb13_003_tradeoff.png", dpi=170, bbox_inches="tight"); plt.close(fig)
r = .23; assert cpi(0) * r < 1 < cpi(.6) * r; print("at 0.23: no memory", f"{cpi(0) * r:.2f}", "faster; 60 % memory", f"{cpi(.6) * r:.2f}", "slower. No measured clock period exists, so no core is called faster.")
