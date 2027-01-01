#!/usr/bin/env python3
"""Compare the saved RTL traces with the reference traces, then count coverage from the RTL traces."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "CH11/model"))
from programs import *
from step_model import *
from trace_compare import *
ev = R / "evidence/CH11"; rd = lambda p: list(csv.DictReader(open(p))); bad = 0; allrows = []; n = 0
for s in ("smoke", "directed", "boundary", "stops", "seeds", "campaign", "bulk"):
    if s == "bulk":
        ref = []
        for i in range(400): src, g = random_program(SEED + i); ref += [dict(zip(SCHEMA, map(str, row_text(f"seed_{SEED + i}", k, q)))) for k, q in enumerate(run(assemble(src), 1000, State(0, g))[1])]
    else: ref = rd(ev / f"trace_{s}_ref.csv")
    rtl = rd(ev / f"trace_{s}_rtl.csv"); d = compare(ref, rtl); bad += d is not None; n += len(rtl); print(f"{s:9} {len(rtl):6} rows  {report(d)}"); allrows += rtl if s != "campaign" else []
(ev / "trace_bulk_rtl.csv").unlink()
H = Counter(); prev = None
for q in allrows:
    w = int(q["instruction"], 16); d = decode(w); k = d["name"]; ok = q["status"] == "supported"; H[("status", q["status"])] += 1; same = prev and prev["program"] == q["program"]
    if not ok: prev = q; continue
    c = CLASS[k]; H[("instruction", k)] += 1; red = int(q["next_pc"], 16) != u32(int(q["pc"], 16) + 4)
    if c == "BRANCH": H[("branch", k, "taken" if int(q["next_pc"], 16) == u32(int(q["pc"], 16) + d["imm"]) else "not taken")] += 1
    if c in ("JAL", "JALR"): H[("link", k, "x0" if d["rd"] == 0 else "rd")] += 1
    if k in SIZE: H[("offset", k, (int(f"{int(q['mem_wstrb'], 2):04b}"[::-1].index("1")) if c == "STORE" else None))] += 1
    if c == "LOAD" and d["rd"] == 0 and q["mem_read"] == "1" and q["rd_we"] == "0": H["load to x0 reads memory"] += 1
    if c in ("OP", "OP-IMM") and d["rs1"] == 0: H["x0 as source, arithmetic"] += 1
    if c == "BRANCH" and 0 in (d["rs1"], d["rs2"]): H["x0 as source, branch"] += 1
    if q["rd_we"] == "1" and c in ("OP", "OP-IMM", "LOAD", "JALR") and d["rd"] == d["rs1"]: H["rd = rs1"] += 1
    if q["rd_we"] == "1" and c == "OP" and d["rd"] == d["rs2"]: H["rd = rs2"] += 1
    if red: H["forward redirect" if int(q["next_pc"], 16) > int(q["pc"], 16) else "backward redirect"] += 1
    if same and q["mem_read"] == "1" and prev["mem_write"] == "1" and prev["mem_addr"] == q["mem_addr"]: H["store, then load of the same word"] += 1
    prev = q
pts = [("37 instructions of the profile", [H[("instruction", k)] for k in OPS]), ("6 branches, taken and not taken", [H[("branch", b, t)] for b in BR for t in ("taken", "not taken")]), ("JAL and JALR, link to rd and to x0", [H[("link", j, t)] for j in ("jal", "jalr") for t in ("x0", "rd")]),
       ("SB at 4 byte lanes, SH at 2, SW at 1", [H[("offset", "sb", o)] for o in range(4)] + [H[("offset", "sh", o)] for o in (0, 2)] + [H[("offset", "sw", 0)]]), ("5 final status values", [H[("status", s)] for s in STATUS])] + [(k, [H[k]]) for k in ("load to x0 reads memory", "x0 as source, arithmetic", "x0 as source, branch", "rd = rs1", "rd = rs2", "store, then load of the same word", "forward redirect", "backward redirect")]
with open(ev / "core_coverage.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["coverage_point", "bins_hit", "bins", "fewest_hits"]); c.writerows((p, sum(x > 0 for x in v), len(v), min(v)) for p, v in pts)
holes = [p for p, v in pts if min(v) == 0]; print("coverage holes:", holes or "none"); print(f"7 suites, {n} rows, {bad} with a divergence, {len(holes)} coverage holes"); sys.exit(bool(bad or holes))
