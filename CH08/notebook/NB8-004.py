# %% [markdown]
# # NB8-004 Single-Cycle Delay Budget
# All delays are **hypothetical** numbers from the book. This is not timing analysis.
#
# T(OP) = RF + MUX + ALU + WB + SETUP, T(AUIPC) = MUX + ALU + WB + SETUP, T(link) = PC4 + WB + SETUP, T(LUI) = WB + SETUP
#
# **Predict:** OP and OP-IMM are longest, 3.0 ns.
# %%
import csv
D = dict(RF=.8, MUX=.2, ALU=1.5, WB=.2, SETUP=.3, PC4=.5)
PATHS = {"OP": "RF MUX ALU WB SETUP", "OP-IMM": "RF MUX ALU WB SETUP", "AUIPC": "MUX ALU WB SETUP", "Link": "PC4 WB SETUP", "LUI": "WB SETUP"}
T = lambda d: {k: round(sum(d[x] for x in p.split()), 3) for k, p in PATHS.items()}
base = T(D); worst = max(base.values()); print(base, "minimum period", worst, "ns (hypothetical)"); assert base == {"OP": 3.0, "OP-IMM": 3.0, "AUIPC": 2.2, "Link": 1.0, "LUI": .5}
rows = [(k, D[k], *(max(T({**D, k: D[k] * f}).values()) for f in (.75, 1.25))) for k in D]
print("part   delay  period at -25%  period at +25%"); [print(f"{k:6} {v:4.1f}  {lo:8.3f}        {hi:8.3f}") for k, v, lo, hi in rows]; assert rows[-1][2:] == (3.0, 3.0)
with open("../../evidence/CH08/nb8_004_delay_budget.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["part", "delay_ns", "period_minus_25_percent", "period_plus_25_percent"]); c.writerows(rows)
# %% [markdown]
# The register-to-register ALU path decides the period, and the ALU has the largest effect. Changing the PC + 4 adder changes nothing. Real numbers need synthesis and timing analysis.
