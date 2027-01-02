"""Prediction of the first difference of each checker for every defect. Written to CH15/expected/mutations.csv once, before the first RTL run."""
import csv
from programs15 import *
KIND = dict(zip(DEFECTS, ("forwarding selection", "forwarding selection", "schedule control", "schedule control", "schedule control", "source identity", "source identity", "source identity", "forwarding selection", "forwarding selection", "availability")))
def predict():
    P = inside()["campaign"]; rows = []
    for no, d in enumerate(DEFECTS, 1):
        first = {}; top = None
        for n, p in P.items():
            r = first_failures(p[:6], d)
            for c in ORDER:
                if c in r: first.setdefault(c, (n, *r[c]))
            if r and top is None: c = min(r, key=lambda c: (r[c][0], ORDER.index(c))); top = (c, n, *r[c])
        hx = lambda v: f"{16 >> STATUS.index(v):x}" if v in STATUS else f"{v:x}"
        rows.append([no, d, KIND[d], top[0], top[1], top[2] + 1, top[3], top[4], hx(top[5]), hx(top[6])] + [f"{first[c][0]} {first[c][1] + 1} {first[c][3]}" if c in first else "none" for c in ORDER])
    return rows
HEAD = ["no", "defect", "class", "first_checker", "program", "cycle", "stage", "field", "expected", "actual", *ORDER]
if __name__ == "__main__":
    with open(Path(__file__).resolve().parents[1] / "expected/mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(HEAD); c.writerows(predict())
