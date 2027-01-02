#!/usr/bin/env python3
"""After the clean run: (1) commit traces against the oracle, (2) stages, stalls and sources against availability.py, (3) cycles compared with Chapter 14, (4) coverage and dependency counts from the RTL traces."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH15/model"), str(R / "CH11/model")]
from programs15 import *
from hazard_profile import issue
from trace_compare import *
ev = R / "evidence/CH15"; rd = lambda p: list(csv.DictReader(open(p))); bad = []; H = Counter(); S = inside(); nc = ns = stalls = 0; PERF = {}
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
SIG = ("stall", "fwd_a", "fwd_b", "wb_rs1", "wb_rs2", "store_to_load")
for k, P in S.items():
    rtl = rd(ev / f"trace_{k}_rtl.csv"); ref = [dict(zip(SCHEMA, map(str, row_text(x, i, q)))) for x, p in P.items() for i, q in enumerate(p[4])]; d = compare(ref, rtl); nc += len(rtl); bad += [(k, d)] * (d is not None); st = {}; F = PERF.setdefault(k, Counter())
    for q in rd(ev / f"stages_{k}_rtl.csv"): st.setdefault(q["program"], []).append(q)
    for x, (im, g, m, pc, rows, sl, s) in P.items():
        w = simulate(rows, sl); ns += len(w); chain = Counter(); own = {}
        for q, c in zip(st[x], w):
            if [q[a] for a in STAGES] != ["-" if t is None else f"{rows[t]['pc']:08x}" for t in c["stages"]] or [int(q[a]) for a in SIG] != list(map(int, line(c).split()[5:])): bad.append((k, x, "stages or sources", q["cycle"]))
            e = c["stages"][2]; stalls += int(q["stall"]); F["stall"] += int(q["stall"]); i = c["stages"][1]
            if q["stall"] == "1": [H.update([("stall", o)]) for o, z in zip(("rs1", "rs2"), c["id"]) if z[0] == STALL]; F["load_use"] += 1
            if e is not None:
                cl = CLASS.get(rows[e]["decoded"]["name"]); R_ = reads(rows[e])
                for o, code, r_, z in zip(("rs1", "rs2"), (int(q["fwd_a"]), int(q["fwd_b"])), R_, c["ex"]):
                    if r_ is None: continue
                    H["source", o, ("RF or ID", "MEM/WB", "EX/MEM")[code]] += 1; F[("none", "mem_wb", "ex_mem")[code]] += 1
                    if code == 0 and z[0] == WB_ID: H["source", o, "WB to ID"] += 1; F["wb_id"] += 1; F["none"] -= 1
                    if z[1] is not None: pcl = CLASS[rows[z[1]]["decoded"]["name"]]; H["producer", "link" if pcl in ("JAL", "JALR") else pcl] += 1; role = ("store address" if o == "rs1" else "store data") if cl == "STORE" else "load address" if cl == "LOAD" else "branch" if cl == "BRANCH" else "jalr" if cl == "JALR" else "alu"; H["role", role] += 1
                if z_ := [z[1] for z in c["ex"] if z[0] in (EX_MEM, MEM_WB, WB_ID)]: own[e] = max(own.get(y, 0) for y in z_) + 1; H["chain", min(own[e], 4)] += 1
                older = [t for t in c["stages"][3:] if t is not None and rows[t]["rd_we"] and rows[t]["rd"] in [y for y in R_ if y]]; H["repeated rd"] += len(older) == 2 and rows[older[0]]["rd"] == rows[older[1]]["rd"]
                raw = rows[e]["instruction"]; f1, f2 = raw >> 15 & 31, raw >> 20 & 31; near = [rows[t] for t in c["stages"][3:] if t is not None]; H["x0 producer ignored"] += any(t["decoded"]["rd"] == 0 and CLASS.get(t["decoded"]["name"]) not in (None, "STORE", "BRANCH") for t in near) and 0 in (f1, f2); H["unused field ignored"] += any(t["rd_we"] and (t["rd"] == f1 and R_[0] is None or t["rd"] == f2 and R_[1] is None) for t in near)
            H["store_to_load"] += int(q["store_to_load"])
        for dep in dependencies(rows): F["dep", min(dep[4], 4)] += 1
        F["instructions"] += len(rows); F["cycles"] += len(w) - 1; F["ch14"] += issue(rows)[-1] + 5
print(*map(str, bad[:3]))
for q in rd(ev / "reset_depth_rtl.csv"): H["reset", q["waiting"]] += 1
v = lambda key, L: [H[(key, *x) if isinstance(x, tuple) else (key, x)] for x in L]
pts = [("rs1 and rs2 from register file, WB to ID, MEM/WB, EX/MEM", v("source", [(o, s) for o in ("rs1", "rs2") for s in ("RF or ID", "WB to ID", "MEM/WB", "EX/MEM")])), ("Load-use stall for rs1 and rs2", v("stall", ("rs1", "rs2"))), ("Producer classes: ALU, immediate, LUI, AUIPC, link, load", v("producer", ("OP", "OP-IMM", "LUI", "AUIPC", "link", "LOAD"))),
       ("Readers: ALU, load address, store address, store data, branch, JALR", v("role", ("alu", "load address", "store address", "store data", "branch", "jalr"))), ("Two writers of the same register in EX/MEM and MEM/WB", [H["repeated rd"]]), ("x0 as destination, then x0 read", [H["x0 producer ignored"]]), ("Unused rs field equal to an older rd", [H["unused field ignored"]]), ("Dependency chain of 1, 2, 3 and more", v("chain", (1, 2, 3, 4))), ("Store bytes given to the next load", [H["store_to_load"]]), ("Reset without and with a waiting instruction", v("reset", ("0", "1")))]
table_csv("hazard_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in y), len(y), min(y)) for p, y in pts]); holes = [p for p, y in pts if min(y) == 0]
NAME = {"matrix": "Producer and reader matrix", "dense": "Dependent random programs", "bulk": "Random programs of Chapter 11", "isa": "ISA15 programs"}
table_csv("performance.csv", ("programs", "instructions", "cycles_chapter_14", "cycles_chapter_15", "cpi_chapter_15", "load_use_stalls"), [(t, PERF[k]["instructions"], PERF[k]["ch14"], PERF[k]["cycles"], f"{PERF[k]['cycles'] / PERF[k]['instructions']:.2f}", PERF[k]["load_use"]) for k, t in NAME.items()])
table_csv("dependencies.csv", ("programs", "distance_1", "distance_2", "distance_3", "from_ex_mem", "from_mem_wb", "from_wb_to_id", "stalls"), [(NAME[k], *(PERF[k]["dep", i] for i in (1, 2, 3)), PERF[k]["ex_mem"], PERF[k]["mem_wb"], PERF[k]["wb_id"], PERF[k]["load_use"]) for k in ("dense", "bulk")])
print("coverage holes:", holes or "none"); print(f"{nc} commits equal to the oracle, {ns} cycles equal in stages, stalls and sources, {stalls} stalls, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
