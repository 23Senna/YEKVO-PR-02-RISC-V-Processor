# %% [markdown]
# # NB01-001 Number Representation Explorer
# **Prediction (before running):** -13 in 8 bits is 11110011. 15+1 wraps to 0. 7+1 becomes 1000, read as -8. With the wrong threshold only 1000 fails.
# %%
import sys; sys.path.insert(0, "../model")
from bits import mask, to_bits, as_unsigned, as_signed
print("-13 in 8 bits:", to_bits(-13, 8)); assert to_bits(-13, 8) == "11110011"
# %% [markdown]
# ## All 4-bit patterns, both interpretations
# %%
print("pattern unsigned signed")
for p in range(16): print(f"{to_bits(p,4)}    {as_unsigned(p,4):>3}     {as_signed(p,4):>3}")
# %% [markdown]
# ## Boundary cases: wraparound
# %%
for a, b in ((15, 1), (7, 1)):
    r = (a + b) & mask(4); print(f"{a}+{b} -> {to_bits(r,4)} unsigned {as_unsigned(r,4)} signed {as_signed(r,4)}")
# %% [markdown]
# ## Injected defect: wrong signed threshold
# %%
def bad_signed(p, w): return p - (1 << w) if p > (1 << (w - 1)) else p      # defect: '>' instead of '>='
fails = [(to_bits(p,4), as_signed(p,4), bad_signed(p,4)) for p in range(16) if bad_signed(p,4) != as_signed(p,4)]
print("failing patterns (pattern, correct, defective):", fails); assert fails == [("1000", -8, 8)]
# %% [markdown]
# **Explanation.** The stored bits are the same in both columns. Only the chosen interpretation gives the top bit weight +8 or -8, so bits alone do not carry signedness.
#
# **Reflection.** The defect hides in every pattern except the most negative one, so a test without that boundary would pass.
