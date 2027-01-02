"""Prediction of the first difference of each checker for every connection defect. Written to CH17/expected/mutations.csv once, before the first RTL run."""
import csv
from programs17 import *
OWN = {"Commit rd from EX/MEM": ("C36", "HDS-PI-026, 027"), "Forwarding selects A and B exchanged": ("C17", "HDS-PI-022"), "Removal of IF/ID not connected": ("C24", "HDS-PI-024, 028"), "Stall has priority over stop and redirect": ("C22", "HDS-PI-012, 028"), "Store data taken before forwarding": ("C20", "HDS-PI-025"), "Byte enable one cycle late": ("C31", "HDS-PI-025, 026"),
       "Load value goes to the rd of ID/EX": ("C33", "HDS-PI-033"), "Memory request without the valid bit": ("C27", "HDS-PI-032, 034"), "Commit trace shows the write before the permission": ("C39", "HDS-PI-037, 038"), "EX/MEM forwarding carries the MEM/WB value": ("C18", "HDS-PI-023"), "IF/ID takes the next PC": ("C02", "HDS-PI-007, 031"), "Reset not connected to MEM/WB": ("C40", "HDS-PI-014")}
def predict():
    P = suites17()["campaign"]; rows = []; hx = lambda v: f"{16 >> STATUS.index(v):x}" if v in STATUS else f"{v:x}"
    for no, d in enumerate(DEFECTS17[:-1], 1):
        first = {}; top = None
        for n, p in P.items():
            r = first_failures17(p, d)
            for c in ORDER17:
                if c in r: first.setdefault(c, (n, *r[c]))
            if r and top is None: c = min(r, key=lambda c: (r[c][0], ORDER17.index(c))); top = (c, n, *r[c])
        rows.append([no, d, *OWN[d], top[0], top[1], top[2] + 1, top[3], top[4], hx(top[5]), hx(top[6])] + [f"{first[c][0]} {first[c][1] + 1} {first[c][3]}" if c in first else "none" for c in ORDER17])
    return rows
HEAD = ["no", "defect", "connection", "requirement", "first_checker", "program", "cycle", "stage", "field", "expected", "actual", *ORDER17]
if __name__ == "__main__":
    with open(Path(__file__).resolve().parents[1] / "expected/mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(HEAD); c.writerows(predict())
