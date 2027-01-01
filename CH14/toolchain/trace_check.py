#!/usr/bin/env python3
"""After the clean run: (1) commit traces against the oracle, (2) stage traces against the schedule model, (3) cycles of the three cores, (4) coverage counted from the RTL traces."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH14/model"), str(R / "CH11/model"), str(R / "CH13/model")]
from programs14 import *
from schedule import expected_phases
from trace_compare import *
ev = R / "evidence/CH14"; rd = lambda p: list(csv.DictReader(open(p))); bad = []; H = Counter(); S = inside(); nc = ns = 0
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
for k, P in S.items():
    rtl = rd(ev / f"trace_{k}_rtl.csv"); ref = [dict(zip(SCHEMA, map(str, row_text(x, i, q)))) for x, p in P.items() for i, q in enumerate(p[4])]; d = compare(ref, rtl); nc += len(rtl); bad += [(k, d)] * (d is not None)
    st = {}
    for q in rd(ev / f"stages_{k}_rtl.csv"): st.setdefault(q["program"], []).append([q[x] for x in STAGES])
    for x, (im, g, m, pc, rows, sl, s) in P.items():
        occ = occupancy(fetch_list(sl)) + [[None] * 5]; want = [["-" if t is None else f"{rows[t]['pc']:08x}" for t in o] for o in occ]; ns += len(occ); prev = None
        if st[x] != want: bad.append((k, x, "stages"))
        for a, t in zip(st[x], occ):
            H["depth", 5 - a.count("-")] += 1
            for i, v in enumerate(a):
                H["stage", STAGES[i], v != "-"] += 1
                if v != "-" and i > 1: H["class", STAGES[i], CLASS.get(rows[t[i]]["decoded"]["name"], "none")] += 1
            if a[4] != "-" and prev: H["commit", "back to back"] += 1
            prev = a[4] != "-"
            if any(a[i] == "-" and "-" != a[i - 1] and any(y != "-" for y in a[i + 1:]) for i in range(1, 4)): H["commit", "empty slot between"] += 1
        for i, q in enumerate(rows):
            H["status", q["status"]] += 1; c = CLASS.get(q["decoded"]["name"])
            if q["status"] == "supported" and c not in ("STORE", "BRANCH"): H["write", "x0" if not q["rd_we"] else "load" if c == "LOAD" else "link" if c in ("JAL", "JALR") else "result"] += 1
            for j in range(max(0, i - 5), i):
                r = rule(rows[j], q)
                if r and sl[i] - sl[j] == r[0]: H["limit", r[1]] += 1
T3 = rd(ev / "three_cores_rtl.csv"); g = {}
for q in T3:
    n = int(q["instructions"]); rows = S[q["suite"]][q["program"]][4]; mc = sum(len(expected_phases(CLASS.get(r["decoded"]["name"]), r["status"] in ("deferred", "illegal"))) for r in rows)
    if (int(q["single_cycle"]), int(q["multi_cycle"]), int(q["pipeline"])) != (n, mc, S[q["suite"]][q["program"]][5][-1] + 5): bad.append(("cycles", q))
    key = {"free": "200 hazard-free programs, no empty slots", "bulk": "400 random programs, empty slots added", "seeds": "5 recorded seeds, empty slots added"}.get(q["suite"], q["program"]); v = g.setdefault(key, [0] * 4); [v.__setitem__(i, v[i] + int(q[x])) for i, x in enumerate(("instructions", "single_cycle", "multi_cycle", "pipeline"))]
show = ["A", "B", "C", *ISA, "ten", *list(g)[-3:]]; table_csv("three_cores.csv", ("program", "instructions", "single_cycle", "multi_cycle", "pipeline", "pipeline_cpi"), [(x, *g[x], f"{g[x][3] / g[x][0]:.2f}") for x in dict.fromkeys(show) if x != "ten"])
for q in rd(ev / "reset_depth_rtl.csv"): H["reset", int(q["instructions_in_pipeline"])] += 1
v = lambda key, L: [H[(key, *x) if isinstance(x, tuple) else (key, x)] for x in L]; CL = ("OP", "OP-IMM", "LUI", "AUIPC", "LOAD", "STORE", "BRANCH", "JAL", "JALR")
pts = [("5 stages, used and empty", v("stage", [(s, b) for s in STAGES for b in (True, False)])), ("0 to 5 instructions in the pipeline", v("depth", range(6))), ("9 instruction classes in EX, MEM and WB", v("class", [(s, c) for s in STAGES[2:] for c in CL])), ("Commits back to back, and an empty slot between", v("commit", ("back to back", "empty slot between"))), ("5 final status values", v("status", STATUS)),
       ("Write value: result, load, link, x0", v("write", ("result", "load", "link", "x0"))), ("Reset with 0 to 4 instructions after IF", v("reset", range(5))), ("Smallest allowed distance: RAW, MEM, FLOW", v("limit", ("RAW", "MEM", "FLOW")))]
table_csv("core_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in v), len(v), min(v)) for p, v in pts]); holes = [p for p, v in pts if min(v) == 0]; print("coverage holes:", holes or "none", *map(str, bad[:3]))
print(f"{nc} commits equal to the oracle, {ns} cycles equal to the schedule model, {sum(int(q['instructions']) for q in T3)} instructions equal on three cores, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
