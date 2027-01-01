#!/usr/bin/env python3
"""After the clean run: (1) commit traces against the oracle and against the saved traces of the single-cycle core,
(2) phase traces against the schedule model, no effect before COMMIT, (3) cycle counts, (4) coverage counted from the RTL traces."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH13/model"), str(R / "CH11/model")]
from phase_model import *
from programs13 import *
from trace_compare import *
ev = R / "evidence/CH13"; old = R / "evidence/CH11"; rd = lambda p: list(csv.DictReader(open(p))); bad = []; H = Counter(); n = k = 0; cpi = {}; eq = []
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
for s in (*SUITES, "seeds", "bulk"):
    rtl = rd(ev / f"trace_{s}_rtl.csv"); ref = [dict(zip(SCHEMA, map(str, row_text(f"seed_{SEED + i}", j, q)))) for i in range(400) for j, q in enumerate(random_case(SEED + i)[3])] if s == "bulk" else rd(ev / f"trace_{s}_ref.csv")
    d = compare(ref, rtl); n += len(rtl); bad += [s] * (d is not None); o = old / f"trace_{s}_rtl.csv"; sc = "not in Chapter 11"
    if s != "isa" and o.exists():
        q = [x for x in rtl if x["program"] != "limits"]; e = compare(rd(o), q); sc = "equal" if e is None else "DIFFERENT"; k += len(q); bad += [s + " single-cycle"] * (e is not None)
    eq.append((s, len(rtl), "equal" if d is None else "DIFFERENT", sc)); print(f"{s:9} {len(rtl):6} commits  oracle {eq[-1][2]:9}  single-cycle core: {sc}")
    for q in rtl:
        dd = decode(int(q["instruction"], 16)); c = CLASS.get(dd["name"], "none"); ok = q["status"] == "supported"; H["status", q["status"]] += 1; H["class and status", c, q["status"]] += 1
        if not ok: H["effect", "suppressed"] += 1; continue
        red = int(q["next_pc"], 16) != u32(int(q["pc"], 16) + 4); H["effect", "register" if q["rd_we"] == "1" else "store" if q["mem_write"] == "1" else "redirect only" if red else "PC only"] += 1
        if c == "BRANCH": H["branch", int(q["next_pc"], 16) == u32(int(q["pc"], 16) + dd["imm"])] += 1
        if c in ("JAL", "JALR"): H["jump", c] += 1
        if c in ("LOAD", "STORE"): H["memory", dd["name"]] += 1
        if c == "STORE": H["lane", dd["name"], q["mem_wstrb"]] += 1
table_csv("equivalence.csv", ("suite", "commits", "oracle", "single_cycle_core"), eq); runs = 0
for s in (*SUITES, "seeds"):
    P = {}
    for q in rd(ev / f"path_{s}_rtl.csv"): P.setdefault((q["program"], int(q["index"])), []).append(q)
    prev = None
    for (name, i), cyc in P.items():
        d = decode(int(cyc[-1]["instr_q"], 16)); path = "".join(q["phase"] for q in cyc); want = expected_phases(CLASS.get(d["name"]), d["status"] != "supported"); runs += 1; H["schedule", len(path)] += 1; cpi.setdefault((s, name), []).append(len(path))
        if path != want: bad.append((name, i, path, want))
        if any(q[f] == "1" for q in cyc[:-1] for f in ("rf_we", "mem_write", "pc_we")) or len({q["pc"] for q in cyc}) != 1: bad.append((name, i, "early effect"))
        for a, b in zip(path, path[1:]): H["transition", a + b] += 1
        if i: H["transition", "CF"] += 1
        for p in path: H["state", p] += 1
table_csv("cycle_counts.csv", ("program", "instructions", "cycles", "cpi"), [(p, len(v), sum(v), f"{sum(v) / len(v):.2f}") for (s, p), v in cpi.items() if s in ("directed", "isa") or p in ("limits", "boundary")])
g = lambda key, vals: [H[(key, *v) if isinstance(v, tuple) else (key, v)] for v in vals]
pts = [("5 controller states", g("state", "FDXMC")), ("7 state changes of the zero-wait core", g("transition", ("FD", "DX", "DC", "XM", "XC", "MC", "CF"))), ("Schedules of 3, 4 and 5 cycles", g("schedule", (3, 4, 5))), ("8 loads and stores by width", g("memory", SIZE)), ("SB at 4 lanes, SH at 2, SW at 1", g("lane", [("sb", f"{1 << i:04b}") for i in range(4)] + [("sh", "0011"), ("sh", "1100"), ("sw", "1111")])),
       ("Branch taken and not taken", g("branch", (True, False))), ("JAL and JALR", g("jump", ("JAL", "JALR"))), ("5 final status values", g("status", STATUS)), ("Load and store, accepted and misaligned", g("class and status", [(c, t) for c in ("LOAD", "STORE") for t in ("supported", "access_misaligned")])), ("Branch, JAL and JALR with a misaligned target", g("class and status", [(c, "target_misaligned") for c in ("BRANCH", "JAL", "JALR")])),
       ("Commit effect: register, store, redirect only, PC only, suppressed", g("effect", ("register", "store", "redirect only", "PC only", "suppressed")))]
table_csv("core_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in v), len(v), min(v)) for p, v in pts]); holes = [p for p, v in pts if min(v) == 0]; print("coverage holes:", holes or "none", *bad[:4])
print(f"{n} commits equal to the oracle, {k} also equal to the single-cycle core, {runs} phase sequences, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
