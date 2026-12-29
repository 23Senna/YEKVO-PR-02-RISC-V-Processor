# %% [markdown]
# # NB4-001 Width-Bounded Arithmetic
# **Predict:** addition wraps for a+b >= 2^N; subtraction borrows when a < b. The number of wrapping additions is 2^N(2^N - 1)/2.
# %%
import sys; sys.path.insert(0, "../model")
from alu_model import addsub, signed
print("width  pairs  carry  borrow  add overflow  sub overflow")
for w in range(2, 9):
    n = 2 ** w; c = b = va = vs = 0
    for x in range(n):
        for y in range(n):
            r, k, v = addsub(x, y, 0, w); assert r + k * n == x + y and (signed(r, w) == signed(x, w) + signed(y, w)) == (not v); c += k; va += v
            r, k, v = addsub(x, y, 1, w); assert r - (1 - k) * n == x - y and (signed(r, w) == signed(x, w) - signed(y, w)) == (not v); b += 1 - k; vs += v
    print(f"{w:>5} {n*n:>6} {c:>6} {b:>7} {va:>13} {vs:>13}"); assert c == b == n * (n - 1) // 2
# %% [markdown]
# ## Wraparound boundaries in four bits
# %%
for x, y, s in ((15,1,0),(7,1,0),(0,1,1),(8,1,1)): r, k, v = addsub(x, y, s, 4); print(f"{x} {'-' if s else '+'} {y}: integer {x-y if s else x+y}, stored {r}, carry {k}, overflow {v}")
