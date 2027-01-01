# %% [markdown]
# # NB13-004 Mutation Signature Search
# The predictions in `CH13/expected/mutations.csv` were committed before the first run. This notebook reads the regression result and compares. Run it after `run.py CH13`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from first_divergence import *
P = list(csv.DictReader(open("../expected/mutations.csv"))); O = list(csv.DictReader(open("../../evidence/CH13/defects.csv"))); rows = []
for p in P:
    o = next(r for r in O if r["defect"] == p["defect"] and r["exercise"] == ("NB13-004" if p["instr"] else "RTL13-005 Invalid")); d = parse(o["first_divergence"])
    if d: ok = all(d[k] == p[k] for k in ("program", "instr", "phase", "field", "expected", "actual")); seen = f"{d['program']} instruction {d['instr']}, {d['phase']}, {d['field']}: {d['expected']}, {d['actual']}"; dom = domain(d["field"])
    else: ok = {"12": "goes to COMMIT expected=4 actual=0", "13": "reported as illegal expected=4 actual=10"}[p["no"]] in o["first_divergence"]; seen = o["first_divergence"].split(" ", 2)[2]; dom = "sequencing" if p["no"] == "12" else "architectural effect"
    pred = f"{p['program']} instruction {p['instr']}, {p['phase']}, {p['field']}: {p['expected']}, {p['actual']}" if p["instr"] else f"{p['program']}, {p['field']}: {p['expected']}, {p['actual']}"
    rows.append((p["no"], p["defect"], pred, seen, "equal" if ok else "DIFFERENT", dom, p["hds"])); print(f"{p['no']:>2} {p['defect']:46} {rows[-1][4]:10} {dom:20} {seen}")
with open("../../evidence/CH13/nb13_004_signatures.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["no", "defect", "predicted", "observed", "result", "domain", "hds"]); c.writerows(rows)
print(sum(r[4] == "equal" for r in rows), "of", len(rows), "predictions equal to the observation")
