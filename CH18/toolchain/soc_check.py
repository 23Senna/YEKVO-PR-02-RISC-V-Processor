#!/usr/bin/env python3
"""After the clean run: every request of the RTL against the address oracle and a byte model of the RAM, every commit against the step model, coverage, and the tables of RTL18-001, FAIL18-001 and FPGA18-001."""
import csv, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH18/model"), str(R / "CH11/model")]
from programs18 import *
from trace_compare import *
ev = R / "evidence/CH18"; rd = lambda n: list(csv.DictReader(open(ev / n))); S = suites18(); H = Counter(); bad = []; nc = nr = 0
def table_csv(name, head, rows):
    with open(ev / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
def near(a): return [(n, w) for n, b, s in MAP for w, x in (("first", b), ("last", b + s - 4), ("before", b - 4), ("after", b + s)) if a == x]
for k, D in S.items():
    if k == "boot_real": continue
    rtl = rd(f"trace_{k}_rtl.csv"); ref = []; Q = {}
    for q in rd(f"requests_{k}_rtl.csv"): Q.setdefault(q["program"], []).append(q)
    for x, e in D.items():
        rows, u, s = run_soc(*e); nc += len(rows); ref += [dict(zip(SCHEMA, map(str, row_text(x, i, q)))) for i, q in enumerate(rows)]; mem = {a + i: w >> 8 * i & 255 for a, w in e[2].items() for i in range(4)}; last = rows[-1]["cycle"]
        got = [q for q in rtl if q["program"] == x]; bad += [(k, x, "commit cycle")] * ([int(q["cycle"]) for q in got] != [q["cycle"] + 1 for q in rows]); [q.update(cycle=str(i)) for i, q in enumerate(got)]
        H["fetch outside"] += any(region(q["pc"]) != "ROM" for q in rows); H["stop"] += rows[-1]["status"] != "supported"; H["ignored"] += u.ignored; H["frame"] += len(u.frames); H["back to back"] += sum(b[0] - a[0] <= 10 * e[3] + 20 for a, b in zip(u.frames, u.frames[1:]))
        want = [(q["cycle"], q["pc"], int(q["mem_write"]), q["mem_addr"] & ~3, q["mem_wstrb"], q["mem_wdata"] if q["mem_write"] else 0) for q in rows if q["mem_read"] or q["mem_write"]]; have = [(int(q["cycle"]), int(q["pc"], 16), int(q["write"]), int(q["address"], 16) & ~3, int(q["byte_enable"], 2), int(q["write_data"], 16) if q["write"] == "1" else 0) for q in Q.get(x, [])]; bad += [(k, x, "request list", w, h) for w, h in zip(want, have) if w != h] + [(k, x, "number of requests", len(want), len(have))] * (len(want) != len(have))
        for q in Q.get(x, []):
            a, be, w = int(q["address"], 16), q["byte_enable"], q["write"] == "1"; o = data_owner(a); g = lambda: sum(mem.get((a & ~3) + i, 0) << 8 * i for i in range(4)); nr += 1; lane = [i for i in range(4) if be[3 - i] == "1"]
            if (q["sel_ram"], q["sel_uart"], q["unmapped"]) != tuple(str(int(z)) for z in (o == "RAM", o == "UART", o is None)): bad.append((k, x, "owner", q))
            if o == "RAM":
                before = g()
                if w:
                    for i in lane: mem[(a & ~3) + i] = int(q["write_data"], 16) >> 8 * i & 255
                if (int(q["ram_word_before"], 16), int(q["ram_word_after"], 16)) != (before, g()) or not w and int(q["read_data"], 16) != before: bad.append((k, x, "RAM word", q))
                H["be", be if w else "read"] += 1
            else:
                if q["ram_word_before"] != q["ram_word_after"]: bad.append((k, x, "RAM changed by a request of another owner", q))
                if o is None and not w and int(q["read_data"], 16): bad.append((k, x, "value without owner", q))
            H["owner", o, w] += 1; H["accept"] += q["uart_accept"] == "1"; H["status", q["read_data"][-1]] += o == "UART" and not w and a & 15 == 4
            for z in near(a & ~3): H["edge", z] += 1
    F = list(rtl[0]); bad += [(k, "commit", a, b) for a, b in zip(ref, rtl) if any(a[f] != b[f] for f in F)] + [(k, "number of commits")] * (len(ref) != len(rtl))          # memory fields are compared in the request list
print(*map(str, bad[:3]), sep="\n"); M = rd("checker_matrix.csv")
for q in M: H["seen", q["first_difference"].split()[0]] += 1
v = lambda a, L: [H[a, x] for x in L]
pts = [("Load and store for RAM, UART and no owner", [H["owner", o, w] for o in ("RAM", "UART", None) for w in (False, True)]), ("RAM byte enables 1, 2, 4, 8, 3, C, F", v("be", ("0001", "0010", "0100", "1000", "0011", "1100", "1111"))), ("First and last word of each region, word before and after", v("edge", [z for n, b, s in MAP for z in ((n, "first"), (n, "last"), (n, "after"), *(((n, "before"),) if b else ()))])), ("UART byte accepted, write while busy, two bytes in a row", [H["accept"], H["ignored"], H["back to back"]]), ("STATUS read as busy and as free", v("status", "10")),
    ("Fetch outside the boot ROM", [H["fetch outside"]]), ("Stop by an unsupported instruction", [H["stop"]]), ("Defects by first checker: " + ", ".join(sorted({q["first_difference"].split()[0] for q in M})), v("seen", sorted({q["first_difference"].split()[0] for q in M})))]
table_csv("soc_coverage.csv", ("coverage_point", "bins_hit", "bins", "fewest_hits"), [(p, sum(x > 0 for x in y), len(y), min(y)) for p, y in pts]); holes = [p for p, y in pts if min(y) == 0]
# RTL18-001: words before and after every store of the RAM programs
table_csv("rtl18_001_words.csv", ("program", "address", "byte_enable", "write_data", "before", "after"), [(q["program"], q["address"].upper(), q["byte_enable"], q["write_data"].upper(), q["ram_word_before"].upper(), q["ram_word_after"].upper()) for q in rd("requests_mem_rtl.csv") if q["write"] == "1" and q["program"][:2] in ("sb", "sh", "sw")])
# table 18.4 for the store of one byte to the UART
q = next(x for x in rd("requests_char_rtl.csv") if x["write"] == "1"); c = int(q["cycle"]); im, regs, ram, div = S["char"]["one_char"]; rows, u, s = run_soc(im, regs, ram, div)
table_csv("fail18_001_path.csv", ("step", "signal", "cycle", "value"), [("Commit and request origin", "PC, instruction", c, f"{q['pc'].upper()}, sb x5,0(x26)"), ("Data transaction", "address, byte enable, data", c, f"{q['address'].upper()}, {q['byte_enable']}, {q['write_data'].upper()}"), ("Ownership", "RAM, UART, no owner", c, f"{q['sel_ram']}, {q['sel_uart']}, {q['unmapped']}"), ("Target state", "byte accepted, RAM word", c, f"{q['uart_accept']}, unchanged"), ("External effect", "TX line", f"{c + 1} to {c + 10 * div}", "".join(str(u.line(c + 1 + div * i)) for i in range(10)))])
B = rd("trace_boot_rtl.csv"); BQ = rd("requests_boot_rtl.csv"); first = next(q for q in BQ if q["uart_accept"] == "1"); rows, u, s = run_soc(*S["boot"]["boot"])
table_csv("fpga18_001_boot.csv", ("event", "cycle", "value"), [("First fetch", 1, "00000000"), ("First commit", B[0]["cycle"], B[0]["pc"].upper()), ("First store to the RAM", next(q["cycle"] for q in BQ if q["write"] == "1" and q["sel_ram"] == "1"), next(q["address"].upper() for q in BQ if q["write"] == "1" and q["sel_ram"] == "1")), ("First byte to the UART", first["cycle"], first["write_data"].upper()), ("Last byte to the UART", u.frames[-1][0], f"{u.frames[-1][1]:08X}"), ("Text", "-", bytes(b for _, b in u.frames).decode().strip())])
print("coverage holes:", holes or "none"); print(f"{nc} commits and {nr} requests equal to the models, {H['frame']} UART bytes, {len(bad)} differences, {len(holes)} coverage holes" if not bad else f"{len(bad)} differences"); sys.exit(bool(bad or holes))
