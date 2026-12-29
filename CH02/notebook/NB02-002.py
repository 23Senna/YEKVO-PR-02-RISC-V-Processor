# %% [markdown]
# # NB02-002 Boolean Simplification Checker
# **Prediction:** the simplified form ab + c equals the canonical form. The wrong form a + c first differs at a=1, b=0, c=0.
# %%
import sys; sys.path.insert(0, "../model")
from comb import equivalent
n = lambda x: 1 - x
canonical = lambda a, b, c: n(a)&n(b)&c | n(a)&b&c | a&n(b)&c | a&b&n(c) | a&b&c      # minterms 1, 3, 5, 6, 7
simplified = lambda a, b, c: a & b | c
wrong = lambda a, b, c: a | c
print("canonical vs simplified:", "equivalent, all 8 inputs checked" if equivalent(canonical, simplified, 3) is None else "different")
cx = equivalent(canonical, wrong, 3); print("canonical vs wrong: counterexample a,b,c =", cx, "| canonical", canonical(*cx), "wrong", wrong(*cx))
assert equivalent(canonical, simplified, 3) is None and cx == [1, 0, 0]
