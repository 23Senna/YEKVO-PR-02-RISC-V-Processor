# %% [markdown]
# # NB4-003 Exhaustive Small-Width Adder
# **Predict:** with the carry into bit 2 removed, 6 of the 16 low-bit pairs produce that carry, so 6 x 16 = 96 of 256 pairs fail, first at a=1, b=3.
# %%
import sys; sys.path.insert(0, "../model")
from collections import Counter
from alu_model import ripple
P = [(a, b) for a in range(16) for b in range(16)]
assert all(ripple(a, b)[0] + 16 * ripple(a, b)[1] == a + b for a, b in P); print("correct chain: 0 mismatches in 256")
bad = [(a, b) for a, b in P if ripple(a, b, cut=2) != ripple(a, b)]
print("mismatches:", len(bad), "| first: a=%d b=%d" % bad[0]); assert len(bad) == 96 and bad[0] == (1, 3)
print("by low two bits (a, b):", dict(Counter((a % 4, b % 4) for a, b in bad)))
print("error size (correct - broken):", Counter((a + b) - (ripple(a, b, cut=2)[0] + 16 * ripple(a, b, cut=2)[1]) for a, b in bad))
# %% [markdown]
# The defect is active only when bits [1:0] of both operands add to 4 or more, so the result is always 4 too small.
