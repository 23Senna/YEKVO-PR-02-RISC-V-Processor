# %% [markdown]
# # NB7-002 Branch Signedness Matrix
# **Predict:** BEQ and BNE never depend on signedness. BLT and BLTU disagree exactly when the sign bits differ.
# %%
import sys; sys.path.insert(0, "../model")
from control_flow_model import *
V = [0, 1, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]; d = 0
print("rs1       rs2       signed values              BEQ BNE BLT BGE BLTU BGEU")
for a in V:
    for b in V:
        t = {n: f(a, b) for n, f in RELATION.values()}; diff = t["BLT"] != t["BLTU"]; assert diff == ((a >> 31) != (b >> 31)) and diff == (t["BGE"] != t["BGEU"]); d += diff
        print(f"{a:08X}  {b:08X}  {sg(a):11d} {sg(b):11d}    {t['BEQ']:d}   {t['BNE']:d}   {t['BLT']:d}   {t['BGE']:d}   {t['BLTU']:d}    {t['BGEU']:d}   {'<- signedness matters' if diff else ''}")
print(f"{len(V)**2} pairs, {d} where signed and unsigned order disagree. PASS")
