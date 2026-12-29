# %% [markdown]
# # NB4-004 Carry vs Overflow
# **Predict:** all four classes occur in four-bit addition.
# %%
import sys; sys.path.insert(0, "../model")
from alu_model import addsub, signed
cl = {}
for a in range(16):
    for b in range(16): r, c, v = addsub(a, b, 0, 4); cl.setdefault((c, v), []).append((a, b, r))
for k in sorted(cl): a, b, r = cl[k][len(cl[k]) // 2]; print(f"carry={k[0]} overflow={k[1]}: {len(cl[k]):>3} pairs, example {a}+{b}={r} (signed {signed(a,4)}+{signed(b,4)}={signed(r,4)})")
assert len(cl) == 4 and sum(map(len, cl.values())) == 256
# %%
print("rows a = 0..15, columns b = 0..15   . none   c carry   v overflow   B both")
for a in range(16): print(f"{a:>2} ", " ".join({(0,0): ".", (1,0): "c", (0,1): "v", (1,1): "B"}[addsub(a, b, 0, 4)[1:]] for b in range(16)))
# %% [markdown]
# Carry says the unsigned result did not fit. Overflow says the signed result did not fit. Each occurs without the other, so neither can replace the other.
