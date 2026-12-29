# %% [markdown]
# # NB02-001 Multiplexer and Decoder Explorer
# **Prediction:** a four-input mux returns d0, d1, d2, d3 for selectors 0, 1, 2, 3. An enabled decoder has exactly one active line; a disabled one has none.
# With an off-by-one shift, the first failing input is index 0, and every index fails (line k+1 is active instead of k; index 31 activates nothing).
# %%
import sys; sys.path.insert(0, "../model")
from comb import mux, decoder
d = [0xA0, 0xB1, 0xC2, 0xD3]
for s in range(4): print("sel", s, "->", hex(mux(d, s)[0])); assert mux(d, s) == (d[s], 0)
# %% [markdown]
# ## Configurable decoder, exhaustive table (N = 2) and invariants (N = 1 to 5)
# %%
for e in (0, 1):
    for i in range(4): print("enable", e, "index", i, "outputs 3..0:", "".join(map(str, decoder(i, e, 2)[::-1])))
for n in range(1, 6):
    for i in range(2 ** n): assert sum(decoder(i, 1, n)) == 1 and sum(decoder(i, 0, n)) == 0
print("one-hot when enabled, zero when disabled: holds for N = 1 to 5")
# %% [markdown]
# ## Injected defect: off-by-one shift
# %%
bad = lambda i, n=5: [int(k == i + 1) for k in range(2 ** n)]
fails = [i for i in range(32) if bad(i) != decoder(i, 1)]
print("first failing index:", fails[0], "| affected indices:", fails); assert fails == list(range(32))
# %% [markdown]
# ## Vectors exported for RTL
# Written by model/gen_vectors.py (seed 20261229) to evidence/CH02/vectors.
# %%
for f in ("router.txt", "compare.txt"): print(f, sum(1 for _ in open("../../evidence/CH02/vectors/" + f)), "vectors")
