#!/usr/bin/env python3
"""Draw one annotated diagnostic waveform per exercise from its first defect run. Usage: waves.py CH03"""
import csv, importlib.util, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
W = load("edwave", ROOT / "common/scripts/wave.py")
def job(a): W.plot(*a); return Path(a[1]).name
if __name__ == "__main__":
    for ch in sys.argv[1:]:
        ev = ROOT / "evidence" / ch; m = load("t", ROOT / ch / "tests.py"); d = {}
        for r in csv.DictReader(open(ev / "defects.csv")): d.setdefault(r["exercise"], r)
        jobs = []
        for t in m.TESTS:
            r, v = d.get(t["id"]), ev / "waves" / f"{t['id']}_defect1.vcd"
            if not (r and v.exists() and t.get("waves")): continue
            q = re.search(r"t=(\d+)", r["first_divergence"]); tn = float(q[1]) / 1000 if q and int(q[1]) > 0 else None
            jobs.append((str(v), str(ev / "waves" / f"{t['id']}_defect1.png"), t["waves"],
                         f"{t['id']} with defect: {r['defect']}\nDashed line = first divergence. " + re.sub(r"MISMATCH t=\d+ ", "", r["first_divergence"])[:88], tn))
        with ProcessPoolExecutor(5) as ex: print(*ex.map(job, jobs))
