# %% [markdown]
# # NB5-001 Architectural Register-State Model
# **Predict:** x0 always reads 0 and is never stored; every other index keeps its own value.
# %%
import sys; sys.path.insert(0, "../model")
from regfile_model import RegFile
f = RegFile(); print("x5 before any write:", f.read(5))
for i in range(32): f.write(1, i, 100 + i)
assert [f.read(i) for i in range(32)] == [0] + list(range(101, 132)); print("32 indices checked; x0 =", f.read(0), "| x0 stored:", 0 in f.x, "| x5,x5 =", f.read_pair(5, 5))
