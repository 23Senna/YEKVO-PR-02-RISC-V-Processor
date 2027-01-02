#!/usr/bin/env python3
"""After the clean run: (1) commit traces against the oracle, (2) stages, stalls, sources, redirect, stop, removal and memory requests against integration.py, (3) performance counters, (4) coverage (book table 17.16),
(5) tables for RTL17-002 (state), RTL17-003 (store chain, memory before and after), RTL17-004 (MEM/WB, commit, register file) and ISA17-001."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH17/model"), str(R / "CH11/model")]
from programs17 import *
from trace_compare import *
ev = R / "evidence/CH17"; rd = lambda n: list(csv.DictReader(open(ev / n))); bad = []; H = Counter(); S = suites17(); nc = ns = 0; PERF = {}; T = Counter()
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
SIG = ("stall", "fwd_a", "fwd_b", "wb_rs1", "wb_rs2", "redirect", "stop"); W = {}
for k, P in S.items():
    rtl = rd(f"trace_{k}_rtl.csv"); ref = [dict(zip(SCHEMA, map(str, row_text(x, i, q)))) for x, p in P.items() for i, q in enumerate(p[4][:p[5]])]; d = compare(ref, rtl); nc += len(rtl); bad += [(k, d)] * (d is not None); st = {}; F = PERF.setdefault(k, Counter())
    for q in rd(f"stages_{k}_rtl.csv"): st.setdefault(q["program"], []).append(q)
    for x, (im, g, m, pc, rows, n, end) in P.items():
        w = W[k, x] = simulate17(im, rows, n); ns += len(w); hx = lambda t: "-" if t is None else f"{rows[t]['pc'] if t >= 0 else address(t):08x}"; bad += [(k, x, "cycles", len(st[x]), len(w))] * (len(st[x]) != len(w))
        for i, (q, c) in enumerate(zip(st[x], w)):
            o = c["stages"]; acc = o[2] is not None and o[2] >= 0; want = line17(c).split()[5:]; got = [q[a] for a in SIG]; skip = set() if acc else {1, 2}; skip |= set() if o[1] is not None and o[1] >= 0 else {3, 4}; r = request(rows[o[3]]) if o[3] is not None and o[3] >= 0 else (0, 0, 0, 0, 0)
            if [q[a] for a in STAGES] != [hx(t) for t in o] or any(a != b for j, (a, b) in enumerate(zip(got, want)) if j not in skip) or q["kill"] != ("111" if c["stop"] else "011" if c["redirect"] else "000") or (q["req"], q["we"], q["be"]) != (str(r[0]), str(r[1]), f"{r[3]:04b}"): bad.append((k, x, "stages, control or request", q["cycle"]))
            for z, y in (("stall", q["stall"] == "1"), ("redirect", q["redirect"] == "1"), ("stop", q["stop"] == "1"), ("removed", len(c["dead"])), ("requests", q["req"] == "1")): T[z] += y; F[z] += y
            if acc:
                for j, z in enumerate(c["ex"]): F["forwarded"] += z[0] in (EX_MEM, MEM_WB); H["src", j, z[0]] += z[0] in (EX_MEM, MEM_WB); H["src", j, "RF"] += reads(rows[o[2]])[j] is not None and z[0] not in (EX_MEM, MEM_WB)
            if o[1] is not None and o[1] >= 0 and not c["stall"]: F["forwarded"] += sum(map(bool, c["wb"])); H["wb", 0] += bool(c["wb"][0]); H["wb", 1] += bool(c["wb"][1])
            H["stall"] += c["stall"]; H["stop with stall"] += c["stall"] and c["stop"]; H["redirect after stall"] += i >= 2 and c["redirect"] and w[i - 2]["stall"]; H["empty MEM"] += o[3] is None; H["empty WB"] += o[4] is None and i > 4; H["store then load"] += r[0] and not r[1] and i > 0 and w[i - 1]["stages"][3] is not None and w[i - 1]["stages"][3] >= 0 and rows[w[i - 1]["stages"][3]]["mem_write"]
            for t in c["dead"] if c["redirect"] else ():
                e = decode(im.get(address(t), 0)); H["dead rf"] += rejected_row(im, address(t))["rd_we"]; H["dead store"] += CLASS.get(e["name"]) == "STORE"
        for q in rows[:n]:
            c = CLASS.get(q["decoded"]["name"]) if q["status"] == "supported" else None; H["commit", c or q["status"]] += 1
            if q["status"] == "supported": H["size", q["decoded"]["name"]] += 1; H["be", q["mem_wstrb"]] += q["mem_write"]
        F["instructions"] += n; F["cycles"] += len(w)
print(*map(str, bad[:3]), sep="\n")
for q in rd("reset_depth_rtl.csv"): H["reset", q["instructions_in_pipeline"]] += q["first_commit_cycle"] == "5"
M = rd("checker_matrix.csv"); v = lambda key, L: [H[(key, x)] for x in L]; KIND = {"none": 0}
for q in M: H["seen", q["first_difference"].split()[0]] += 1
CL = sorted({c for c in CLASS.values()}); pts = [("Reset, first fetch, first commit with 0 to 4 old instructions in the pipeline", v("reset", "01234")), ("Operand A and B from register file, EX/MEM, MEM/WB", [H["src", j, s] for j in (0, 1) for s in ("RF", EX_MEM, MEM_WB)]), ("rs1 and rs2 in ID from WB", v("wb", (0, 1))), ("Load-use stall", [H["stall"]]), ("Stall together with a stop; stall followed by its redirect", [H["stop with stall"], H["redirect after stall"]]), ("Redirect removes a register write", [H["dead rf"]]), ("Redirect removes a store", [H["dead store"]]),
       ("Load and store sizes", v("size", ("lb", "lh", "lw", "lbu", "lhu", "sb", "sh", "sw"))), ("Byte enables 1, 2, 4, 8, 3, C, F", v("be", (1, 2, 4, 8, 3, 12, 15))), ("Load directly after a store", [H["store then load"]]), ("Empty slot in MEM and in WB", [H["empty MEM"], H["empty WB"]]), (f"Commit of each of {len(CL)} instruction classes", v("commit", CL)), ("Stop by each of 4 statuses", v("commit", STATUS[1:])), ("Connection defects by first checker: " + ", ".join(sorted({q["first_difference"].split()[0] for q in M})), v("seen", sorted({q["first_difference"].split()[0] for q in M})))]
table_csv("integration_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in y), len(y), min(y)) for p, y in pts]); holes = [p for p, y in pts if min(y) == 0]
NAME = {"golden": "Golden program", "directed": "Directed programs", "isa": "ISA16 programs", "flow": "Random branch programs", "dense": "Dependent random programs of Chapter 15", "bulk": "Random programs of Chapter 11", "mixed": "Random mixed programs of Chapter 17"}
table_csv("performance.csv", ("programs", "instructions", "cycles", "cpi", "forwarded_operands", "stalls", "redirects", "removed", "memory_requests"), [(t, *(PERF[k][a] for a in ("instructions", "cycles")), f"{PERF[k]['cycles'] / PERF[k]['instructions']:.2f}", *(PERF[k][a] for a in ("forwarded", "stall", "redirect", "removed", "requests"))) for k, t in NAME.items()])
def stages(suite, prog, name):
    im, _, _, _, rows, n, _ = S[suite][prog]; w = W[suite, prog]; q = [x for x in rd(f"stages_{suite}_rtl.csv") if x["program"] == prog]; tx = lambda p: "-" if p == "-" else text(im[int(p, 16)]) if int(p, 16) in im else "word 0"
    table_csv(name, ("cycle", "IF", "ID", "EX", "MEM", "WB", "event"), [(x["cycle"], *(tx(x[a]) for a in STAGES), ", ".join(filter(None, ("stall" if x["stall"] == "1" else "", "redirect" if x["redirect"] == "1" else "", "stop" if x["stop"] == "1" else "", *(f"{'AB'[j]} from {('', 'MEM/WB', 'EX/MEM')[int(x[a])]}" if x[a] != "0" else "" for j, a in enumerate(("fwd_a", "fwd_b"))), *(f"{a} from WB" if x["wb_" + a] == "1" else "" for a in ("rs1", "rs2")))))) for x in q])
stages("golden", "golden", "isa17_001_cycles.csv"); stages("chain", "store_chain", "rtl17_003_cycles.csv")
im, _, _, _, rows, n, end = S["golden"]["golden"]; table_csv("isa17_001_commits.csv", ("commit", "pc", "instruction", "effect", "expected"), [(i + 1, q["pc"][-2:].upper(), text(im[int(q["pc"], 16)]) if int(q["pc"], 16) in im else "word 0", f"x{q['rd']} = {int(q['rd_data'], 16)}" if q["rd_we"] == "1" else f"memory[{int(q['mem_addr'], 16)}] = {int(q['mem_wdata'], 16)}" if q["mem_write"] == "1" else "stop, illegal" if q["status"] != "supported" else f"next PC {q['next_pc'][-2:].upper()}", "equal" if q["next_pc"] == f"{rows[i]['next_pc']:08x}" and q["rd_data"] == f"{rows[i]['rd_data']:08x}" and q["mem_wdata"] == f"{rows[i]['mem_wdata']:08x}" else "DIFFERENT") for i, q in enumerate(rd("trace_golden_rtl.csv"))])
B = [q for q in rd("boundary_chain_rtl.csv")]; X = [q for q in rd("stages_campaign_rtl.csv") if q["program"] == "stop_wait"]; im2 = S["campaign"]["stop_wait"][0]; t2 = lambda p: "-" if p == "-" else text(im2[int(p, 16)]) if int(p, 16) in im2 else "word 0"
table_csv("rtl17_002_state.csv", ("cycle", "PC", "ID", "EX", "MEM", "stall", "stop", "kill"), [(q["cycle"], q["IF"][-2:].upper(), t2(q["ID"]), t2(q["EX"]), t2(q["MEM"]), q["stall"], q["stop"], q["kill"]) for q in X])
# RTL17-003: one store through the boundaries
im3, _, mem3, _, rows3, n3, end3 = S["chain"]["store_chain"]; C = [q for q in B if q["program"] == "store_chain"]; out = []; words = {a // 4 * 4: v_ for a, v_ in mem3.items()}; before = dict(words)
for q in rows3[:n3]:
    if not q["mem_write"]: continue
    p = f"{q['pc']:08x}"; e = next(c for c in C if c["ex_valid"] == "1" and c["ex_pc"] == p); m = next(c for c in C if c["mem_valid"] == "1" and c["mem_pc"] == p); f = next(c for c in C if c["wb_valid"] == "1" and c["wb_pc"] == p); U = lambda x: x.upper(); out += [(text(q["instruction"]), "EX, after forwarding", e["cycle"], U(e["ex_result"]), U(e["ex_store_data"]), "-", "-"), (text(q["instruction"]), "EX/MEM", m["cycle"], U(m["mem_result"]), U(m["mem_store_data"]), "-", "-"), (text(q["instruction"]), "memory port", m["cycle"], U(m["port_addr"]), U(m["port_wdata"]), m["port_be"], m["port_we"])]
    if (m["port_addr"], m["port_wdata"], m["port_be"], m["port_we"]) != (f"{q['mem_addr']:08x}", f"{q['mem_wdata']:08x}", f"{q['mem_wstrb']:04b}", "1") or int(f["cycle"]) != int(m["cycle"]) + 1: bad.append(("store chain", p))
    a = int(m["port_addr"], 16); words[a] = sum((int(m["port_wdata"] if m["port_be"][3 - i] == "1" else f"{words.get(a, 0):08x}", 16) >> 8 * i & 255) << 8 * i for i in range(4))
table_csv("rtl17_003_store.csv", ("instruction", "boundary", "cycle", "address", "data", "byte_enable", "write"), out); ch = [a for a in sorted(words) if words[a] != before.get(a, 0)]; table_csv("rtl17_003_memory.csv", ("word_address", "before", "after", "oracle"), [(f"{a:08X}", f"{before.get(a, 0):08X}", f"{words[a]:08X}", f"{end3[1].get(a, 0):08X}") for a in ch]); bad += [("memory", a) for a in ch if words[a] != end3[1].get(a, 0)]
# RTL17-004: the same instruction in MEM/WB, at the commit port and at the register file
im4 = S["chain"]["commit_mix"][0]; Q = [q for q in B if q["program"] == "commit_mix" and q["wb_valid"] == "1"]; U = str.upper; out = []
for q in Q:
    w1 = q["rf_we"] == "1"; out.append((q["wb_pc"][-2:].upper(), text(im4[int(q["wb_pc"], 16)]) if int(q["wb_pc"], 16) in im4 else "word 0", q["wb_status"], f"x{q['wb_rd']}, {U(q['wb_data'])}" if w1 else "-", f"x{q['trace_rd']}, {U(q['trace_data'])}" if q["trace_we"] == "1" else "-", f"x{q['rf_waddr']}, {U(q['rf_wdata'])}" if w1 else "no write", f"x{q['mem_rd']}"))
    if w1 and not out[-1][3] == out[-1][4] == out[-1][5]: bad.append(("commit", q["wb_pc"]))
table_csv("rtl17_004_commit.csv", ("pc", "instruction", "status", "mem_wb", "commit_trace", "register_file", "rd_in_ex_mem"), out)
print("coverage holes:", holes or "none"); print(f"{nc} commits equal to the oracle, {ns} cycles equal in stages, control and requests, {T['stall']} stalls, {T['redirect']} redirects, {T['stop']} stops, {T['removed']} removed, {T['requests']} memory requests, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
