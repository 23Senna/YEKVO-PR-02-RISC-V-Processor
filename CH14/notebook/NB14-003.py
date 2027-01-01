# %% [markdown]
# # NB14-003 Hazard-Free Program Generator
# The generator remembers the destinations of the last three instructions and never reads them. Branches are not taken. A load never follows directly after a store to the same word.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs14 import *
L, g = hazard_free_program(SEED, 12); p = make(L, g, {}); print("seed", SEED); print(*(f"  {i:2}  {text(q['instruction']):24} reads {sorted(sources(q['decoded']))} writes {'x%d' % q['rd'] if q['rd_we'] else '-'}" for i, q in enumerate(p[4])), sep="\n"); print("violations:", violations(p[4], p[5])); assert not violations(p[4], p[5])
# %% [markdown]
# One deliberate violation: one instruction now reads the destination of the instruction before it.
# %%
i = next(i for i in range(1, 12) if p[4][i - 1]["rd_we"]); M_ = list(L); M_[i] = f"add x1,x{p[4][i - 1]['rd']},x0"; q = make(M_, g, {}, slots=p[5]); v = violations(q[4], q[5]); print(M_[i - 1], "->", M_[i]); print("REJECTED", v[0]); assert ("RAW", i - 1, i, 1, 4, 15) in v
# %%
n = bad = 0
for s in range(1000): L, g = hazard_free_program(s); q = make(L, g, {}); n += len(L); bad += bool(violations(q[4], list(range(len(L)))))
print(f"1000 seeds, {n} instructions, {bad} programs with a violation"); assert bad == 0
rows = []
for name, (src, k) in OUTSIDE.items():
    im = assemble(src); s, r = run(im, 50, State(0, R0, MEM0), 1, max(im) + 4); v = violations(r, list(range(len(r))))[0]; rows.append((name, src.split("\n")[v[1]], text(r[v[2]]["instruction"]), v[0], v[3], v[4], f"Chapter {v[5]}")); print("REJECTED", *rows[-1], sep=" | ")
with open("../../evidence/CH14/profile_rejections.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["program", "instruction", "next_executed", "rule", "distance", "needed", "solved_in"]); w.writerows(rows)
# %%
import subprocess; r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "../model"], capture_output=True, text=True); print(r.stdout.strip().splitlines()[-1].split(" in ")[0]); assert r.returncode == 0
