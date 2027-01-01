# %% [markdown]
# # HDS14-001 Reconstruct HDS-PL-026 from Meaning to Evidence
# addi x5, x2, 7 with x2 = 10, then two independent instructions. Architecture view and tables: `CH14/selected_hds/HDS-PL-026.md`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs14 import *
p = inside()["golden"]["golden"]; q = p[4][0]; occ = occupancy(fetch_list(p[5])); cyc = commit_cycles(occ)[0][0] + 1; ev = "../../evidence/CH14/"
print(f"1 Meaning (step model): {text(q['instruction'])}: {R0[2]} + 7 = {q['rd_data']}, destination x{q['rd']}"); print("2 Schedule model: commit in cycle", cyc); assert (q["rd"], q["rd_data"], cyc) == (5, 17, 5)
r = list(csv.DictReader(open(ev + "trace_golden_rtl.csv")))[0]; s = [x for x in csv.DictReader(open(ev + "stages_golden_rtl.csv")) if x["WB"] == "00001000"][0]; print(f"3 RTL: PC {r['pc']}, x{r['rd']} = {int(r['rd_data'], 16)}, {r['status']}, cycle {s['cycle']}"); assert (r["rd"], int(r["rd_data"], 16), s["cycle"]) == ("5", 17, "5")
# %%
D = [d for d in csv.DictReader(open(ev + "defects.csv")) if d["exercise"] == "HDS14-001"]; out = [("Correct RTL", "x5 = 17 in cycle 5", "PASS")]
for d in D: assert d["verdict"] == "DETECTED"; f = dict(x.split("=") for x in d["first_divergence"].split() if "=" in x); print("4 Defect:", d["defect"], "->", d["first_divergence"]); "assertion" in d["defect"] or out.append((d["defect"], f"cycle {f['cycle']}, {f['stage']}, {f['field']}: expected {int(f['expected'], 16)}, actual {int(f['actual'], 16)}", "FAIL"))
a, b = D[0]["first_divergence"], D[1]["first_divergence"]; assert "cycle=5 stage=WB field=rd expected=5 actual=9" in a and "cycle=5 stage=WB field=rd expected=5 actual=c" in b; out.append(("Repaired RTL", "x5 = 17 in cycle 5", "PASS"))
with open(ev + "hds_pl_026.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["rtl", "observation", "result"]); w.writerows(out)
# %% [markdown]
# Architectural observation: PC, rd, data, status, other registers. Cycle observation: stage and cycle 5. Outside this chapter: clock speed, area, power, test structures, physical sign-off, silicon.
