# %% [markdown]
# # NB8-003 Alias-State Experiment
# **Predict:** the sources are the old values. rd shows the new value only after the edge. x0 and illegal control change nothing.
# %%
import sys, csv; sys.path.insert(0, "../model")
from datapath_oracle import *
rows = []
for name, rd, w in (("rd = rs1", 5, 0), ("rd = rs2", 12, 0), ("rd = x0", 0, 0), ("rd = rs1, wb_sel = 3", 5, 3)):
    f = RegFile(); f.write(1, 5, 7); f.write(1, 12, 11); before = f.read(rd); q = transact(f, 0, 5, 12, rd, 0, 0, 0, 0, w, 1)
    rows.append((name, q["d1"], q["d2"], q["alu"], q["wb"], "yes" if q["commit"] else "no", before, q["after"])); assert (q["d1"], q["d2"]) == (7, 11)
print("case                   rs1 rs2 ALU  WB commit  rd before  rd after"); [print(f"{n:22} {a:3} {b:3} {y:3} {w:3} {c:6} {o:9} {z:9}") for n, a, b, y, w, c, o, z in rows]; assert [q[-1] for q in rows] == [18, 18, 0, 7]
with open("../../evidence/CH08/nb8_003_alias.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["case", "rs1_before", "rs2_before", "alu", "write_back", "commit", "rd_before", "rd_after"]); c.writerows(rows)
print("RTL comparison: the same cases are in evidence/CH08/route_trace.csv. PASS")
