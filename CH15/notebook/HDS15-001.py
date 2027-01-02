# %% [markdown]
# # HDS15-001 Reconstruct HDS-DH-026 from Meaning to Evidence
# add x5,x2,x3 then sub x6,x5,x4. Architecture view and tables: `CH15/selected_hds/HDS-DH-026.md`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs15 import *
ev = "../../evidence/CH15/"; rd = lambda n: list(csv.DictReader(open(ev + n))); G = inside()["golden"]; p = G["golden"]; a, b = p[4]; w = simulate(*p[4:6])
print(f"1 Meaning: {text(a['instruction'])} = {a['rd_data']}; {text(b['instruction'])} = {b['rd_data']} (old x5 would give {R1[5] - R1[4]})"); assert (a["rd_data"], b["rd_data"]) == (17, 14)
c = next(i for i, x in enumerate(w) if x["stages"][2] == 1); print(f"2 Availability model: sub is in EX in cycle {c + 1}, rs1 from {w[c]['ex'][0][0]}, rs2 from {w[c]['ex'][1][0]}, stalls {sum(x['stall'] for x in w)}"); assert (c + 1, w[c]["ex"][0][0]) == (4, EX_MEM)
t = [q for q in rd("trace_golden_rtl.csv") if q["program"] == "golden"]; s = [q for q in rd("stages_golden_rtl.csv") if q["program"] == "golden"]; print(f"3 RTL: cycle 4 select {s[3]['fwd_a']}, x{t[1]['rd']} = {int(t[1]['rd_data'], 16)}"); assert s[3]["fwd_a"] == "2" and int(t[1]["rd_data"], 16) == 14
# %%
D = [d for d in rd("defects.csv") if d["exercise"] == "HDS15-001"]; out = [("Correct RTL", "x6 = 14 and, with two writers, x6 = 2", "PASS")]
for d in D[:2]: f = dict(x.split("=") for x in d["first_divergence"].split() if "=" in x); assert d["verdict"] == "DETECTED"; out.append((d["defect"], f"{f['program']}, cycle {f['cycle']}, {f['stage']}, {f['field']}: expected {f['expected']}, actual {f['actual']}", "FAIL"))
out.append(("Repaired RTL", "x6 = 14 and x6 = 2", "PASS")); assert [o[1] for o in out[1:3]] == ["golden, cycle 4, EX, fwd_a: expected 2, actual 0", "priority, cycle 5, EX, fwd_a: expected 2, actual 1"]; print(*(f"4 {' | '.join(o)}" for o in out), sep="\n"); assert all(d["repaired"] == "PASS" for d in D)
q = [x for _, x, _ in HazardPipe(p[0], State(0, R1, MEM0), DEFECTS[0]).run([True] * 2) if x][1]; print("  wrong result with the first defect:", q["rd_data"]); assert q["rd_data"] == 97; out[1] = (out[1][0], out[1][1] + ", x6 = 97", "FAIL")
with open(ev + "hds_dh_026.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["rtl", "observation", "result"]); w.writerows(out)
