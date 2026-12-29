# %% [markdown]
# # NB4-002 Independent ALU Model
# The model is `model/alu_model.py`; its 21 unit tests are in `model/test_alu_model.py`. **Predict:** see CH04/predictions.md.
# %%
import sys; sys.path.insert(0, "../model")
from alu_model import *
for a, b, op in ((0xFFFFFFFF,1,0),(0x7FFFFFFF,1,0),(0x80000000,1,1),(0,1,1)): print(f"{OPS[op]} {a:08X},{b:08X} ->", {k: (f"{v:08X}" if k == "result" else v) for k, v in alu(op, a, b).items()})
# %%
a, b = 0x80000005, 3
for op in range(16): m = alu(op, a, b); print(f"{op:X} {OPS[op] if op < 10 else 'illegal':8} {m['result']:08X} illegal={m['illegal']}")
