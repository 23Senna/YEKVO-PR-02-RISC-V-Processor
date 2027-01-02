#!/usr/bin/env python3
"""After the clean run: (1) commit traces against the oracle, (2) stages, stalls, sources, redirect, stop and removal against authority.py, (3) cycles compared with Chapter 15, (4) coverage (book table 16.18), (5) authority ledger of the ISA16 programs from the RTL trace."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH16/model"), str(R / "CH11/model")]
from programs16 import *
from trace_compare import *
ev = R / "evidence/CH16"; rd = lambda p: list(csv.DictReader(open(p))); bad = []; H = Counter(); S = suites16(); nc = ns = 0; PERF = {}; T = Counter()
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
SIG = ("stall", "fwd_a", "fwd_b", "wb_rs1", "wb_rs2", "store_to_load", "redirect", "stop"); led = []
for k, P in S.items():
    rtl = rd(ev / f"trace_{k}_rtl.csv"); ref = [dict(zip(SCHEMA, map(str, row_text(x, i, q)))) for x, p in P.items() for i, q in enumerate(p[4])]; d = compare(ref, rtl); nc += len(rtl); bad += [(k, d)] * (d is not None); st = {}; F = PERF.setdefault(k, Counter())
    for q in rd(ev / f"stages_{k}_rtl.csv"): st.setdefault(q["program"], []).append(q)
    for x, (im, g, m, pc, rows, gaps, s) in P.items():
        w = simulate16(im, rows, gaps); ns += len(w); hx = lambda t: "-" if t is None else f"{rows[t]['pc'] if t >= 0 else address(t):08x}"
        for i, (q, c) in enumerate(zip(st[x], w)):
            S_ = c["stages"]; acc = S_[2] is not None and S_[2] >= 0; want = line16(c).split()[5:]; got = [q[a] for a in SIG]; skip = set() if acc else {1, 2}; skip |= set() if S_[1] is not None and S_[1] >= 0 else {3, 4}
            if [q[a] for a in STAGES] != [hx(t) for t in S_] or any(a != b for j, (a, b) in enumerate(zip(got, want)) if j not in skip) or q["kill"] != ("111" if c["stop"] else "011" if c["redirect"] else "000"): bad.append((k, x, "stages or control", q["cycle"]))
            T["stall"] += q["stall"] == "1"; T["redirect"] += q["redirect"] == "1"; T["stop"] += q["stop"] == "1"; T["removed"] += len(c["dead"]); F["stall"] += q["stall"] == "1"; F["redirect"] += q["redirect"] == "1"; F["stop"] += q["stop"] == "1"; F["removed"] += len(c["dead"])
            if c["redirect"]:
                r = rows[S_[2]]; H["op", r["name"] if CLASS[r["name"]] == "BRANCH" else CLASS[r["name"]]] += 1; H["taken", 1] += CLASS[r["name"]] == "BRANCH"; H["depth", len(c["dead"])] += 1; H["direction", "back" if r["next_pc"] < r["pc"] else "forward"] += 1; H["next word"] += r["next_pc"] == r["pc"] + 4
                for z in c["ex"]: H["after", z[0]] += z[0] in (EX_MEM, MEM_WB)
                H["after stall"] += i >= 2 and w[i - 2]["stall"]; H["older in MEM"] += S_[3] is not None; H["older store"] += S_[3] is not None and rows[S_[3]]["mem_write"]
            if acc and not c["redirect"] and not c["stop"] and CLASS.get(rows[S_[2]]["name"]) == "BRANCH": H["taken", 0] += 1; H["not", rows[S_[2]]["name"]] += 1
            for t in c["dead"]:
                e = decode(im.get(address(t), 0)); cl = CLASS.get(e["name"]); H["dead", "register write" if rejected_row(im, address(t))["rd_we"] else "store" if cl == "STORE" else "branch" if cl == "BRANCH" else "unhandled" if e["status"] != "supported" else "other"] += 1; H["dead", "jump"] += cl in ("JAL", "JALR")
            if c["stop"]: H["status", rows[S_[3]]["status"]] += 1; H["stop with stall"] += c["stall"]; H["stop over redirect"] += S_[2] is not None and S_[2] < 0 and decode(im.get(address(S_[2]), 0))["name"] in ("jal", "jalr", "beq"); H["stop depth", len(c["dead"])] += 1
            if S_[2] is None: H["empty EX, no redirect"] += q["redirect"] == "0"
        F["instructions"] += len(rows); F["cycles"] += len(w) - 1; F["ch15"] += len(simulate(rows, flow_slots(rows))) - 1
        if k == "isa":
            for no, p_, ok, own, stg in ledger(im, rows, w):
                seen = any(q["WB"] == f"{p_:08x}" for q in st[x]); eff = [q for q in rtl if q["program"] == x and q["pc"] == f"{p_:08x}" and (q["rd_we"] == "1" or q["mem_write"] == "1" or q["next_pc"] != f"{p_ + 4:08x}")]; bad += [(x, p_, "ledger")] * (seen != ok); e = eff[0] if eff else None
                led.append((x, no, text(im[p_]) if p_ in im else "-", "accepted" if ok else "rejected", stg or "-", "yes" if seen else "no", "-" if e is None else f"x{e['rd']} = {e['rd_data'].upper()}" if e["rd_we"] == "1" else f"next {e['next_pc'].upper()}" if e["mem_write"] == "0" else "store"))
print(*map(str, bad[:3]))
for q in rd(ev / "reset_depth_rtl.csv"): H["reset", q["redirect_or_stop"]] += 1
v = lambda key, L: [H[(key, x)] for x in L]; BR = ("beq", "bne", "blt", "bge", "bltu", "bgeu")
pts = [("Redirect by each of 6 branches, JAL and JALR", v("op", (*BR, "JAL", "JALR"))), ("Each of 6 branches not taken", v("not", BR)), ("Removed instructions in one redirect: 0, 1, 2", v("depth", (0, 1, 2))), ("Removed: register write, store, branch, jump, unhandled", v("dead", ("register write", "store", "branch", "jump", "unhandled"))), ("Redirect after forwarding from EX/MEM and MEM/WB", v("after", (EX_MEM, MEM_WB))), ("Redirect after a load-use stall", [H["after stall"]]), ("Target forward and backward", v("direction", ("forward", "back"))), ("Target is the next word", [H["next word"]]),
       ("Older instruction, and older store, in MEM at the redirect", [H["older in MEM"], H["older store"]]), ("Empty EX slot without redirect", [H["empty EX, no redirect"]]), ("Stop by each of 4 statuses", v("status", STATUS[1:])), ("Stop together with a stall", [H["stop with stall"]]), ("Stop with a jump or branch in EX", [H["stop over redirect"]]), ("Reset without and with a redirect or stop", v("reset", ("0", "1")))]
table_csv("control_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in y), len(y), min(y)) for p, y in pts]); holes = [p for p, y in pts if min(y) == 0]
NAME = {"isa": "ISA16 programs", "flow": "Random branch programs", "bulk": "Random programs of Chapter 11", "dense": "Dependent random programs of Chapter 15"}
table_csv("performance.csv", ("programs", "instructions", "cycles_chapter_15", "cycles_chapter_16", "cpi_chapter_16", "load_use_stalls", "redirects", "removed"), [(t, PERF[k]["instructions"], PERF[k]["ch15"], PERF[k]["cycles"], f"{PERF[k]['cycles'] / PERF[k]['instructions']:.2f}", PERF[k]["stall"], PERF[k]["redirect"], PERF[k]["removed"]) for k, t in NAME.items()])
table_csv("isa16_ledger.csv", ("program", "fetch", "instruction", "path", "removed_in", "commit", "effect"), led)
print("coverage holes:", holes or "none"); print(f"{nc} commits equal to the oracle, {ns} cycles equal in stages and control, {T['redirect']} redirects, {T['stop']} stops, {T['removed']} removed instructions, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
