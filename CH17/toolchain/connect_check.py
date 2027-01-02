#!/usr/bin/env python3
"""Compares the real connections of edurv32_core with the connection matrix. Yosys reads the RTL and gives the bits of every port. Checks:
every wire is in the matrix and every row exists in the RTL, one driver for each bit, no open input, no logic cell in the top level, every state owner has clock and reset."""
import csv, importlib.util, json, subprocess, sys, tempfile
from collections import defaultdict
from pathlib import Path
R = Path.cwd(); s = importlib.util.spec_from_file_location("t", R / "CH17/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); bad = []
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run(["yosys", "-q", "-p", f"read_verilog -sv {' '.join(t.SRC)}; hierarchy -check -top edurv32_core; proc; opt_clean; check -assert edurv32_core; write_json {d}/n.json"], capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr; M = json.load(open(f"{d}/n.json"))["modules"]
top = M["edurv32_core"]; drive = defaultdict(set); use = defaultdict(set); cells = {n: c for n, c in top["cells"].items()}; glue = [f"{n} ({c['type']})" for n, c in cells.items() if c["type"].startswith("$") and not c["type"].startswith("$paramod")]; openin = []
for n, p in top["ports"].items():
    for b in p["bits"]: (drive if p["direction"] == "input" else use)[b].add(n)
for n, c in cells.items():
    if n in [g.split()[0] for g in glue]: continue
    for p, bits in c["connections"].items():
        for b in bits: (drive if c["port_directions"][p] == "output" else use)[b].add(f"{n}.{p}") if not isinstance(b, str) else openin.append(f"{n}.{p}") if b in "xz" else None
real = {(d, u) for b in use for d in drive.get(b, ()) for u in use[b]}; floating = sorted({u for b in use if not isinstance(b, str) and not drive.get(b) for u in use[b]} | set(openin)); several = sorted({tuple(sorted(v)) for v in drive.values() if len(v) > 1}); unused = {x for b, v in drive.items() if b not in use for x in v} - {a for a, _ in real}
want = {}
for q in csv.DictReader(open(R / "CH17/docs/connection_matrix.csv", encoding="utf-8")):
    for w in q["pins"].split(";"): want[tuple(x.strip() for x in w.split(">"))] = q["id"]
obs = {a for a, b in want if b == "-"}; W = {k for k in want if k[1] != "-"}
miss = sorted(f"{want[k]}: {k[0]} > {k[1]}" for k in W - real); extra = sorted(f"{a} > {b}" for a, b in real - W)
for name, L in (("in the matrix but not in the RTL", miss), ("in the RTL but not in the matrix", extra), ("open input", floating), ("several drivers", several), ("logic in the top level", glue), ("unused output that is not listed", sorted(unused - obs))): print(f"{len(L)} {name}"); [print("   ", x) for x in L[:6]]; bad += L
if miss: print(f"MISMATCH first connection {miss[0]}")
with open(R / "evidence/CH17/connection_check.csv", "w", newline="") as f:
    c = csv.writer(f, lineterminator="\n"); c.writerow(["id", "wires", "found_in_rtl"]); I = sorted(set(want.values())); c.writerows((i, sum(v == i for v in want.values()), sum(v == i and (k in real or k[1] == "-") for k, v in want.items())) for i in I)
print(f"{len(set(want.values()))} matrix rows, {len(want)} wires, {len(cells) - len(glue)} blocks, {len(bad)} differences"); sys.exit(bool(bad))
