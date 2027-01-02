#!/usr/bin/env python3
"""Tables from the tool reports: resources, timing, hashes. Called by build.sh with its work folder and the evidence folder."""
import csv, hashlib, json, re, subprocess, sys
from pathlib import Path
B, O = map(Path, sys.argv[1:]); R = Path(__file__).resolve().parents[2]
def table(name, head, rows):
    with open(O / name, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
def cells(p):
    D = {}
    for l in open(p):
        if m := re.match(r"^\s+(\d+)\s+(?:[\d.e+]+\s+)?([A-Z$]\w+)\s*$", l) or re.match(r"^\s+([A-Z$]\w+)\s+(\d+)\s*$", l): a, b = m.groups(); n, k = (int(a), b) if a.isdigit() else (int(b), a); D[k] = n
    return D
x, e = cells(O / "arty_resources.txt"), cells(O / "ulx3s_resources.txt"); T = json.load(open(O / "ulx3s_timing.json")); U = T["utilization"]; s = lambda D, r: sum(n for k, n in D.items() if re.fullmatch(r, k))
ram = {"RAM32M": 4, "RAM64M": 4, "RAM32X1D": 2, "RAM64X1D": 2, "RAM128X1D": 4, "RAM256X1S": 4, "RAM32X1S": 1, "RAM64X1S": 1, "RAM128X1S": 2, "RAM64M8": 8}
table("resources.csv", ("resource", "arty_xc7a100t", "available_arty", "ulx3s_lfe5u_25f", "available_ulx3s"), [("LUT, logic", s(x, r"LUT\d|INV"), 63400, U["TRELLIS_COMB"]["used"], U["TRELLIS_COMB"]["available"]), ("LUT, memory", sum(n * ram.get(k, 0) for k, n in x.items()), 19000, f"{4 * s(e, 'TRELLIS_DPR16X4')} (in the row above)", "-"), ("Flip-flops", s(x, r"FD\w+"), 126800, U["TRELLIS_FF"]["used"], U["TRELLIS_FF"]["available"]), ("Block RAM", s(x, r"RAMB\w+"), 135, U["DP16KD"]["used"], U["DP16KD"]["available"]), ("Latches", s(x, r"LD\w+"), "-", s(e, r"\w*LATCH\w*"), "-")])
(clk, f), = T["fmax"].items(); P = T["critical_paths"][0]["path"]; d = sum(q["delay"] for q in P); lg = sum(q["delay"] for q in P if q["type"] != "routing"); nm = lambda q: q["from"]["cell"]
table("timing.csv", ("item", "value"), [("Clock", "clk_25mhz"), ("Required", f"{f['constraint']:.2f} MHz, 40.00 ns"), ("Reached", f"{f['achieved']:.2f} MHz, {1000 / f['achieved']:.2f} ns"), ("Margin", f"{40 - 1000 / f['achieved']:.2f} ns"), ("Longest path, logic and wires", f"{lg:.2f} ns and {d - lg:.2f} ns"), ("Result", "met" if f["achieved"] >= f["constraint"] else "NOT met")])
h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); src = subprocess.run([sys.executable, str(R / "CH18/fpga/sources.py"), "ulx3s"], capture_output=True, text=True, check=True).stdout.split(); L = [("RTL of the ULX3S build", hashlib.sha256("".join(h(R / q) for q in src).encode()).hexdigest())]
L += [(n, h(R / p)) for n, p in (("Memory map", "CH18/config/memory_map.csv"), ("Clock and baud", "CH18/config/soc.csv"), ("Boot program", "CH18/sw/boot.hex"), ("Pins ULX3S", "CH18/fpga/ulx3s.lpf"), ("Pins Arty", "CH18/fpga/arty_a7_100t.xdc"))] + [("Netlist Arty", h(B / "arty_netlist.v")), ("Netlist ULX3S", h(B / "ulx3s_netlist.v")), ("Bitstream ULX3S", h(B / "a.bit")), ("Bitstream ULX3S, second build", h(B / "b.bit"))]
table("hashes.csv", ("item", "sha256"), L); same = h(B / "a.bit") == h(B / "b.bit"); S = P[0]["from"]["cell"], P[-1]["to"]["cell"]; (O / "critical_path.txt").write_text(f"{S[0]} -> {S[1]}\n" + "\n".join(f"{q['type']:9} {q['delay']:6.2f} ns {q['from']['cell']} -> {q['to']['cell']}" for q in P) + "\n")
print(f"ULX3S: {f['achieved']:.2f} MHz of {f['constraint']:.2f} MHz, bitstream {(B / 'a.bit').stat().st_size} bytes, two builds {'equal' if same else 'DIFFERENT'}"); print("FPGA FLOW", "PASS" if same and f["achieved"] >= f["constraint"] else "FAIL"); sys.exit(not same or f["achieved"] < f["constraint"])
