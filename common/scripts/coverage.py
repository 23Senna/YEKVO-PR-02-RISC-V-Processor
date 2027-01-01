#!/usr/bin/env python3
"""Code coverage of the unchanged tests, measured by Verilator. Usage: coverage.py CH01 CH02 ...
Writes evidence/CHxx/code_coverage.csv. Line: every branch of the RTL was executed. Toggle: every bit changed in the tests."""
import csv, importlib.util, re, shutil, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from run import ROOT, sh, workdir
def one(a):
    ch, t = a; d = workdir(ch, t)
    try:
        rc, out = sh(["verilator", "--binary", "--timing", "--assert", "--coverage-line", "--coverage-toggle", "--timescale", "1ns/1ps", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-I.", "--top-module", t["top"], "-o", "simv"] + t["src"] + t.get("sva", []) + t["tb"], d)
        if rc: return t["id"], "BUILD-ERROR", {}
        rc, out = sh(["./obj_dir/simv"] + t.get("plus", []), d); hit = defaultdict(int)
        for k, n in re.findall(r"^C '(.*?)' (\d+)$", (d / "coverage.dat").read_text(errors="replace"), re.M):
            f = dict(x.split("\x02", 1) for x in k.split("\x01") if "\x02" in x); page = f.get("page", "").split("/")[0]
            if "/rtl/" in f["f"]: hit[f["f"], "toggle" if "toggle" in page else "line", int(f["l"]), f.get("o", "")] += int(n)
        return t["id"], "PASS" if rc == 0 and re.search(r"^(RESULT )?PASS", out, re.M) else "FAIL", hit
    finally: shutil.rmtree(d, ignore_errors=True)
bad = 0
for ch in sys.argv[1:]:
    s = importlib.util.spec_from_file_location("t", ROOT / ch / "tests.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, [(ch, t) for t in m.TESTS if not t.get("py")]))
    tot = defaultdict(int); [tot.__setitem__(k, tot[k] + n) for _, _, h in R for k, n in h.items()]; rows = []
    for f in sorted({k[0] for k in tot}):
        g = lambda kind: {k: n for k, n in tot.items() if k[0] == f and k[1] == kind}; L, T = g("line"), g("toggle"); miss = lambda q: "; ".join(sorted({f"line {k[2]} {k[3]}".strip() for k, n in q.items() if not n}, key=lambda x: int(x.split()[1])))
        rows.append([f, sum(map(bool, L.values())), len(L), sum(map(bool, T.values())), len(T), miss(L) or "-", miss(T) or "-"])
    with open(ROOT / f"evidence/{ch}/code_coverage.csv", "w", newline="") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow("rtl_file,line_hit,line_points,toggle_hit,toggle_points,line_not_hit,toggle_not_hit".split(",")); w.writerows(rows)
    bad += sum(v != "PASS" for _, v, _ in R); print(ch, [(i, v) for i, v, _ in R if v != "PASS"] or "all tests PASS"); [print("  ", *(str(c)[:150] for c in r), sep=" | ") for r in rows]
sys.exit(bad > 0)
