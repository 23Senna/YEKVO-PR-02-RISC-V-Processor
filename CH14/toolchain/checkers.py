#!/usr/bin/env python3
"""Each campaign defect with all four checkers running to the end: first difference that every checker reports, against the prediction."""
import csv, importlib.util, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
import run
s = importlib.util.spec_from_file_location("t", run.ROOT / "CH14/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); T = dict(next(x for x in t.TESTS if x["id"] == "NB14-004"), keep=[]); P = list(csv.DictReader(open(run.ROOT / "CH14/expected/mutations.csv"))); ok = True; both = 0; out = []
L = re.compile(r"MISMATCH t=\d+ checker=(\w+) program=(\S+) cycle=(\d+) stage=(\w+) field=(\w+) expected=(\w+) actual=(\w+)")
with ThreadPoolExecutor(6) as ex: logs = list(ex.map(lambda m: run.simulate("CH14", T, "icarus", m)["log"], t.CAMPAIGN))
for p, m, log in zip(P, t.CAMPAIGN, logs):
    assert p["defect"] == m["name"]; q = [x.groups() for x in L.finditer(log)]; f = {x[0]: f"{x[1]} {x[2]} {x[4]}" for x in q}; top = q[0] if q else ("none",) * 7
    a = top == tuple(p[k] for k in ("first_checker", "program", "cycle", "stage", "field", "expected", "actual")); b = all(f.get(c, "none") == p[c] for c in ("schedule", "bundle", "invariant", "architecture")); ok &= a; both += a and b
    out.append([p["no"], p["defect"], " ".join(top[:2]) + f" cycle {top[2]} {top[3]} {top[4]}: {top[5]}, {top[6]}", *(f.get(c, "none") for c in ("schedule", "bundle", "invariant", "architecture")), "equal" if a and b else "first equal, one more checker reacts" if a else "DIFFERENT"]); print(*out[-1], sep=" | ")
with open(run.ROOT / "evidence/CH14/checker_matrix.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["no", "defect", "first_difference", "schedule", "bundle", "invariant", "architecture", "prediction"]); c.writerows(out)
print(f"{sum(r[-1] != 'DIFFERENT' for r in out)} of {len(out)} first differences equal to the prediction; {both} of {len(out)} also in every other checker"); sys.exit(not ok)
