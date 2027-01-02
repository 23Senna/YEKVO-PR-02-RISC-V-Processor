# %% [markdown]
# # HDS16-001 Reconstruct HDS-CH-026 from a Blank Page
# beq x0,x0,+12 with two wrong-path writes. Architecture view and tables: `CH16/selected_hds/HDS-CH-026.md`. Run after `run.py CH16`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs16 import *
ev = "../../evidence/CH16/"; rd = lambda n: list(csv.DictReader(open(ev + n))); p = make16(GOLDEN16); w = simulate16(p[0], p[4]); s = p[6]
print(f"1 Meaning: x6 = {s.x[6]:X}, x7 = {s.x[7]:X}, x8 = {s.x[8]:X}; x6 and x8 keep their old values"); assert (s.x[6], s.x[7], s.x[8]) == (0x666, 7, 0x888)
print(f"2 Authority model: redirect in cycle {next(i for i, c in enumerate(w, 1) if c['redirect'])}, removed {[hex(address(t)) for t in w[2]['dead']]}")
t = [q for q in rd("trace_golden_rtl.csv") if q["program"] == "golden"]; g = [q for q in rd("stages_golden_rtl.csv") if q["program"] == "golden"]; print(f"3 RTL: cycle 3 redirect {g[2]['redirect']}, kill {g[2]['kill']}; commits at {[q['pc'][-1] for q in t]}, x{t[1]['rd']} = {int(t[1]['rd_data'], 16)}"); assert g[2]["kill"] == "011" and [int(q["pc"], 16) for q in t] == [0, 12]
# %%
D = [d for d in rd("defects.csv") if d["exercise"] == "HDS16-001"]; out = [("Correct RTL", "x6 = 666, x8 = 888, x7 = 7", "PASS")]
for d in D[:2]: f = dict(x.split("=") for x in d["first_divergence"].split() if "=" in x); assert d["verdict"] == "DETECTED"; out.append((d["defect"], f"{f['program']}, cycle {f['cycle']}, {f['stage']}, {f['field']}: expected {f['expected']}, actual {f['actual']}", "FAIL"))
out.append(("Repaired RTL", "x6 = 666, x8 = 888, x7 = 7", "PASS")); print(*(f"4 {' | '.join(o)}" for o in out), sep="\n"); assert [o[1] for o in out[1:3]] == ["golden, cycle 3, EX, kill: expected 3, actual 1", "golden, cycle 6, WB, rd_we: expected 0, actual 1"] and all(d["repaired"] == "PASS" for d in D)
with open(ev + "hds_ch_026.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["rtl", "observation", "result"]); w.writerows(out)
