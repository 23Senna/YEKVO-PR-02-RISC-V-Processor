# %% [markdown]
# # NB01-002 Truth-Table Generator
# **Prediction:** execute_allowed is 1 only for enable=1, reset=0, illegal=0 (one row of eight).
#
# The contract for `execute_allowed` used here: the processor is enabled, reset is not active, and no illegal instruction was detected (book section 1.3.1).
# %%
import sys; sys.path.insert(0, "../model")
from bits import truth_table
fns = {"AND": (lambda a, b: a & b, ["a", "b"], [0,0,0,1]), "OR": (lambda a, b: a | b, ["a", "b"], [0,1,1,1]), "XOR": (lambda a, b: a ^ b, ["a", "b"], [0,1,1,0]),
       "execute_allowed": (lambda enable, reset, illegal: enable & (1 - reset) & (1 - illegal), ["enable", "reset", "illegal"], [0,0,0,0,1,0,0,0])}
for n, (f, names, expected) in fns.items():
    t = truth_table(f, names); print(n, names); [print("  ", *r[:-1], "->", r[-1]) for r in t]
    assert [r[-1] for r in t] == expected          # expected column written by hand from the contract
# %% [markdown]
# ## Inconsistent width declarations are rejected
# %%
try: truth_table(lambda a, b: a & b, ["a", "b", "c"]); raise AssertionError("not rejected")
except ValueError as e: print("rejected:", e)
