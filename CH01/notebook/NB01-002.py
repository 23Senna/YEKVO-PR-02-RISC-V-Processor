# %% [markdown]
# # NB01-002 Truth-Table Generator
# **Prediction:** execute_allowed is 1 only for valid=1, stall=0, illegal=0 (one row of eight).
#
# The contract for `execute_allowed` used here: execute only when the instruction is valid, the core is not stalled, and the instruction is not illegal.
# %%
import sys; sys.path.insert(0, "../model")
from bits import truth_table
fns = {"AND": (lambda a, b: a & b, ["a", "b"], [0,0,0,1]), "OR": (lambda a, b: a | b, ["a", "b"], [0,1,1,1]), "XOR": (lambda a, b: a ^ b, ["a", "b"], [0,1,1,0]),
       "execute_allowed": (lambda valid, stall, illegal: valid & (1 - stall) & (1 - illegal), ["valid", "stall", "illegal"], [0,0,0,0,1,0,0,0])}
for n, (f, names, expected) in fns.items():
    t = truth_table(f, names); print(n, names); [print("  ", *r[:-1], "->", r[-1]) for r in t]
    assert [r[-1] for r in t] == expected          # expected column written by hand from the contract
# %% [markdown]
# ## Inconsistent width declarations are rejected
# %%
try: truth_table(lambda a, b: a & b, ["a", "b", "c"]); raise AssertionError("not rejected")
except ValueError as e: print("rejected:", e)
