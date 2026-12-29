# %% [markdown]
# # NB3-002 Register Enable Model
# **Predict:** with d = 5, 6, 7, 8, 9 and enable = 1, 0, 0, 1, 0 the stored values are 5, 5, 5, 8, 8.
# %%
import sys; sys.path.insert(0, "../model")
from seq import register
q, out = 0, []
for d, e in zip((5,6,7,8,9), (1,0,0,1,0)): q = register(q, d, e); out.append(q); print(f"d={d} enable={e} -> q={q} ({'capture' if e else 'hold'})")
assert out == [5,5,5,8,8]
# %% [markdown]
# **Modify:** the same inputs with enable ignored give 5, 6, 7, 8, 9, so the first difference is cycle 2.
# %%
bad = [5,6,7,8,9]; print("first difference at cycle", next(i for i, (a, b) in enumerate(zip(out, bad), 1) if a != b))
# %% [markdown]
# **Reflect.** Hold is a real behaviour that must be tested. Data that changes during a hold is what exposes a missing enable.
