# %% [markdown]
# # NB3-001 Edge-Sampling Model
# **Predict:** edges at 5, 15, 25, 35 with changes at 3 (1), 8 (0), 11 (1), 22 (0), 28 (1), 32 (0) capture 1, 1, 0, 0. The pulses at 8-11 and 28-32 are never seen.
# %%
import sys; sys.path.insert(0, "../model")
from seq import sample
tr, ed = [(3,1),(8,0),(11,1),(22,0),(28,1),(32,0)], [5,15,25,35]
q = sample(tr, ed); print("accepted values by edge:", dict(zip(ed, q))); assert q == [1,1,0,0]
# %%
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams["font.family"] = "Liberation Serif"
f, ax = plt.subplots(figsize=(7, 2.2)); T = range(0, 41)
ck = [int(t % 10 >= 5) for t in T]; d = [([0] + [v for a, v in tr if a <= t])[-1] for t in T]; o = [([0] + [v for a, v in zip(ed, q) if a <= t])[-1] for t in T]
for y, (n, s) in enumerate((("sampled output", o), ("data input", d), ("clock", ck))): ax.step(T, [y * 1.5 + v for v in s], "k-", where="post", lw=1); ax.text(-1, y * 1.5 + .4, n, ha="right")
for e in ed: ax.axvline(e, color="k", ls="--", lw=.6)
ax.set_yticks([]); ax.set_xlabel("time"); [ax.spines[k].set_visible(False) for k in ("top", "left", "right")]; f.savefig("../../evidence/CH03/captures/nb3_001.png", dpi=170, bbox_inches="tight"); plt.close(f)
# %% [markdown]
# **Modify:** add a pulse between two edges; the captured values stay the same.
# %%
assert sample(sorted(tr + [(16,0),(18,1)]), ed) == q; print("extra pulse between edges: no change")
# %% [markdown]
# **Reflect.**
# - Setup and hold: the model assumes data is always stable long enough around each edge.
# - Metastability: every sample is exactly 0 or 1 in zero time, so an undecided analog state cannot appear.
# - Changes between edges do not matter because the state is read and written only at an edge.
