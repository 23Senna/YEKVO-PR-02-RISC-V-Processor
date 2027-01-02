#!/usr/bin/env python3
"""Each campaign defect with all checkers running to the end: first difference that every checker reports, against the prediction."""
import csv, importlib.util, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
import run
s = importlib.util.spec_from_file_location("t", run.ROOT / "CH17/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); T = dict(next(x for x in t.TESTS if x["id"] == "DBG17-001"), keep=[]); P = list(csv.DictReader(open(run.ROOT / "CH17/expected/mutations.csv"))); C6 = ("control", "schedule", "source", "bundle", "request", "invariant", "architecture"); ok = True; both = 0; out = []
L = re.compile(r"MISMATCH t=\d+ checker=(\w+) program=(\S+) cycle=(\d+) stage=(\w+) field=(\w+) expected=(\w+) actual=(\w+)")
with ThreadPoolExecutor(6) as ex: logs = list(ex.map(lambda m: run.simulate("CH17", T, "icarus", m)["log"], t.CAMPAIGN))
for p, m, log in zip(P, t.CAMPAIGN, logs):
    assert p["defect"] == m["name"]; q = [x.groups() for x in L.finditer(log)]; f = {x[0]: f"{x[1]} {x[2]} {x[4]}" for x in q}; top = q[0] if q else ("none",) * 7
    a = top == tuple(p[k] for k in ("first_checker", "program", "cycle", "stage", "field", "expected", "actual")); b = all(f.get(c, "none") == p[c] for c in C6); ok &= a; both += a and b
    out.append([p["no"], p["defect"], p["connection"], " ".join(top[:2]) + f" cycle {top[2]} {top[3]} {top[4]}: {top[5]}, {top[6]}", *(f.get(c, "none") for c in C6), "equal" if a and b else "first equal, another checker differs" if a else "DIFFERENT"]); print(*out[-1], sep=" | ")
with open(run.ROOT / "evidence/CH17/checker_matrix.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["no", "defect", "connection", "first_difference", *C6, "prediction"]); c.writerows(out)
print(f"{sum(r[-1] != 'DIFFERENT' for r in out)} of {len(out)} first differences equal to the prediction; {both} of {len(out)} also in every other checker"); sys.exit(not ok)
