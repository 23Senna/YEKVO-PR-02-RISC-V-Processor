# %% [markdown]
# # NB13-001 Temporal State Explorer
# **Predict:** the table `NEED` was written before the run. A register is needed if a later phase reads its value.
# **Test:** one register at a time loses its value right after it was captured. The instruction must then go wrong exactly when the register is needed.
# %%
import sys, csv; sys.path.insert(0, "../model")
from phase_model import *
REG = ["instr_pc", "a", "b", "imm", "exec", "cond", "mdr"]
CASES = {"ADD": ("add x3,x1,x2", {1: 5, 2: 7}, {}), "LOAD": ("lw x5,4(x10)", {10: 0x40}, {0x44: 230}), "STORE": ("sw x2,4(x10)", {2: 9, 10: 0x40}, {}), "BRANCH": ("beq x1,x2,.+16", {1: 5, 2: 5}, {}), "JAL": ("jal x1,.+16", {}, {})}
NEED = {"ADD": {"instr_pc", "a", "b", "exec", "cond"}, "LOAD": {"instr_pc", "a", "imm", "exec", "cond", "mdr"}, "STORE": {"instr_pc", "a", "b", "imm", "exec", "cond"}, "BRANCH": {"instr_pc", "a", "b", "imm", "exec", "cond"}, "JAL": {"instr_pc", "imm", "exec", "cond"}}
def go(src, g, m, lose=None):
    s = State(0x1000, g, m); p = PhaseMachine(s, lose); c = list(p.instruction({0x1000: assemble([src])[0]})); return c, p.snapshot()
rows = []; first = {}
for n, (src, g, m) in CASES.items():
    good, after = go(src, g, m); need = set()
    for r in REG:
        for wrong in (0xBAD0BAD1, 0):    # two wrong values, because one of them can be correct by chance (cond = 1)
            if go(src, g, m, (r, wrong))[1] != after: need.add(r)
    assert need == NEED[n], (n, need ^ NEED[n]); rows.append((n, src, "".join(q["phase"] for q in good), "; ".join(r for r in REG if r in need), "; ".join(r for r in REG if r not in need))); print(f"{n:7}{rows[-1][2]:6} needed: {rows[-1][3]:45} not needed: {rows[-1][4]}")
with open("../../evidence/CH13/nb13_001_lifetimes.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["class", "instruction", "phases", "needed", "not_needed"]); c.writerows(rows)
# %% [markdown]
# Injected defect: the LOAD loses its base operand `a`. First difference?
# %%
g, _ = go(*CASES["LOAD"]); b, _ = go(*CASES["LOAD"], ("a", 0xBAD0BAD1))
for i, (x, y) in enumerate(zip(g, b)):
    d = [k for k in ("phase", *TEMP, "mem_read", "rd_data") if x.get(k) != y.get(k)]; print(x["phase"], "different:", d or "-")
bad = next(x["phase"] for x, y in zip(g, b) if any(x.get(k) != y.get(k) for k in TEMP)); assert bad == "X"; print("first difference in EXECUTE; the wrong register value appears only in COMMIT. Repaired:", go(*CASES["LOAD"])[1] == go(*CASES["LOAD"])[1])
# %% [markdown]
# Lifetime diagram of the LOAD: from the capture to the last use.
# %%
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams["font.family"] = "Liberation Serif"
LIFE = [("instr_q", 1, 5), ("instr_pc_q", 1, 5), ("a_q", 2, 3), ("imm_q", 2, 3), ("exec_q", 3, 5), ("cond_q", 3, 5), ("mdr_q", 4, 5)]
fig, ax = plt.subplots(figsize=(6.4, 2.6))
for i, (n, a, e) in enumerate(LIFE[::-1]): ax.plot([a, e], [i, i], "k-", lw=4, solid_capstyle="butt"); ax.text(-.08, i, n, ha="right", va="center")
for k, p in enumerate(["FETCH", "DECODE", "EXECUTE", "MEMORY", "COMMIT"]): ax.axvline(k, color="k", lw=.5, ls=":"); ax.text(k + .5, len(LIFE) - .2, p, ha="center", fontsize=9)
ax.axvline(5, color="k", lw=.5, ls=":"); ax.set_xlim(0, 5); ax.set_ylim(-.6, len(LIFE) + .3); ax.axis("off"); fig.savefig("../../evidence/CH13/captures/nb13_001_lifetimes.png", dpi=170, bbox_inches="tight"); plt.close(fig); print("diagram saved")
