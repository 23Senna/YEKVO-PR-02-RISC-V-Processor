#!/usr/bin/env python3
"""Each SoC defect with all six checkers running to the end: the first difference of every checker, in the order of the request path, against the prediction."""
import csv, importlib.util, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
import run
s = importlib.util.spec_from_file_location("t", run.ROOT / "CH18/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); T = dict(next(x for x in t.TESTS if x["id"] == "FAIL18-001 Defects"), keep=[]); P = list(csv.DictReader(open(run.ROOT / "CH18/expected/mutations.csv"))); K = ("fetch", "request", "ownership", "target", "external", "architecture"); ok = True; out = []
L = re.compile(r"MISMATCH t=\d+ checker=(\w+) program=(\S+) cycle=(\d+) field=(\w+) expected=(\w+) actual=(\w+)")
with ThreadPoolExecutor(5) as ex: logs = list(ex.map(lambda m: run.simulate("CH18", T, "icarus", m)["log"], t.CAMPAIGN))
for p, m, log in zip(P, t.CAMPAIGN, logs):
    assert p["defect"] == m["name"]; q = [x.groups() for x in L.finditer(log)]; f = {x[0]: f"{x[1]} {x[2]} {x[3]}" for x in q}; top = q[0] if q else ("none",) * 6
    a = top == tuple(p[k] for k in ("first_checker", "program", "cycle", "field", "expected", "actual")); ok &= a; out.append([p["no"], p["defect"], f"{top[0]} {top[1]} cycle {top[2]} {top[3]}: {top[4]}, {top[5]}", *(f.get(c, "none") for c in K), "equal" if a else "DIFFERENT"]); print(*out[-1], sep=" | ")
with open(run.ROOT / "evidence/CH18/checker_matrix.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["no", "defect", "first_difference", *K, "prediction"]); c.writerows(out)
print(f"{sum(r[-1] == 'equal' for r in out)} of {len(out)} first differences equal to the prediction"); sys.exit(not ok)
