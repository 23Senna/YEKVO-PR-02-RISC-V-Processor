# %% [markdown]
# # NB02-003 Critical-Path Estimator
# **Prediction:** a serial four-input AND needs three gate delays, a balanced tree two. Delays are unit values for teaching, not real gate data.
# %%
import sys; sys.path.insert(0, "../model")
from comb import critical_path
pins = {p: 0 for p in "abcd"}
serial = critical_path({**pins, "g1": 1, "g2": 1, "g3": 1}, {"g1": ["a", "b"], "g2": ["g1", "c"], "g3": ["g2", "d"]})
tree = critical_path({**pins, "g1": 1, "g2": 1, "g3": 1}, {"g1": ["a", "b"], "g2": ["c", "d"], "g3": ["g1", "g2"]})
for n, (t, p) in (("serial", serial), ("balanced", tree)): print(f"{n:9} total delay {t} | source {p[0]} | destination {p[-1]} | path {' -> '.join(p)}")
assert (serial[0], tree[0]) == (3, 2)
# %% [markdown]
# ## Field router estimate (illustrative delays: compare 2, AND-OR 2, decode 3)
# %%
r = critical_path({"sel": 0, "rs1": 0, "cmp": 2, "andor": 2, "decode": 3}, {"cmp": ["sel"], "andor": ["cmp", "rs1"], "decode": ["andor"]})
print("router: total", r[0], "path", " -> ".join(r[1])); assert r[0] == 7
