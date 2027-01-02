"""Prediction of the first difference of each checker for every defect. Written to CH16/expected/mutations.csv once, before the first RTL run."""
import csv
from programs16 import *
KIND = dict(zip(DEFECTS16, ("age and removal", "age and removal", "target and state update", "decision", "qualification", "target", "state update priority", "qualification", "age and removal", "side effect", "side effect", "age and removal")))
def predict():
    P = suites16()["campaign"]; rows = []; hx = lambda v: f"{16 >> STATUS.index(v):x}" if v in STATUS else f"{v:x}"
    for no, d in enumerate(DEFECTS16, 1):
        first = {}; top = None
        for n, p in P.items():
            r = first_failures16(p, d)
            for c in ORDER16:
                if c in r: first.setdefault(c, (n, *r[c]))
            if r and top is None: c = min(r, key=lambda c: (r[c][0], ORDER16.index(c))); top = (c, n, *r[c])
        rows.append([no, d, KIND[d], top[0], top[1], top[2] + 1, top[3], top[4], hx(top[5]), hx(top[6])] + [f"{first[c][0]} {first[c][1] + 1} {first[c][3]}" if c in first else "none" for c in ORDER16])
    return rows
HEAD = ["no", "defect", "class", "first_checker", "program", "cycle", "stage", "field", "expected", "actual", *ORDER16]
if __name__ == "__main__":
    with open(Path(__file__).resolve().parents[1] / "expected/mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(HEAD); c.writerows(predict())
