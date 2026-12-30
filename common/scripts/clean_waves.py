#!/usr/bin/env python3
"""Run the correct design of one exercise per chapter and draw its waveform. Usage: clean_waves.py (inside IIC-OSIC-TOOLS)"""
from concurrent.futures import ThreadPoolExecutor
import run, waves
PICK = [("CH01", "RTL01-001", (0, 4)), ("CH02", "Field Router", (0, 8)), ("CH04", "RTL4-005 ALU", (8, 17))]
def job(p):
    ch, i, win = p; m = waves.load(ch, run.ROOT / ch / "tests.py"); t = next(t for t in m.TESTS if t["id"] == i)
    out = run.ROOT / "evidence" / ch / "waves" / f"{i}_clean.vcd"; r = run.simulate(ch, t, "icarus", keep=out)
    return p, t, out, r
with ThreadPoolExecutor(3) as ex: done = list(ex.map(job, PICK))
for (ch, i, win), t, out, r in done:
    print(i, r["verdict"], r["log"].splitlines()[-1])
    if r["verdict"] != "PASS": raise SystemExit("the correct design must pass")
    waves.W.plot(str(out), str(out.with_suffix(".png")), t["waves"], f"{i}, correct design: every check in the test passes", None, win)
