#!/usr/bin/env python3
"""Evidence of the Vivado build: copies the reports (without the computer name) and the bitstream to evidence/CH18/fpga, writes arty_vivado.csv. Run after arty.sh."""
import csv, hashlib, re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; B, O = R / "build/arty", R / "evidence/CH18/fpga"; T = {}
for n in ("timing", "utilization", "drc", "methodology", "route"):
    T[n] = "\n".join(l.rstrip() for l in (B / f"{n}.rpt").read_text(encoding="utf-8", errors="replace").splitlines() if not l.startswith("| Host")) + "\n"
    (O / f"arty_vivado_{n}.rpt").write_text(T[n], encoding="utf-8", newline="\n")
shutil.copy(B / "arty_a7_100t_top.bit", O / "arty_a7_100t_top.bit")
row = re.search(r"Intra Clock Table.*?^\s+clk25\s+([\d. -]+)$", T["timing"], re.S | re.M)[1].split(); wns, whs = float(row[0]), float(row[4]); fail = int(row[2]) + int(row[6]) + int(row[10])
met = "All user specified timing constraints are met." in T["timing"] and not fail; use = lambda k: int(re.search(rf"^\|\s+{k}\s+\|\s+(\d+)", T["utilization"], re.M)[1]); bad = lambda n: int(re.search(r"Checks found: (\d+)", T[n])[1])
err = int(re.search(r"nets with routing errors\.+ :\s+(\d+)", T["route"])[1]); h = hashlib.sha256((O / "arty_a7_100t_top.bit").read_bytes()).hexdigest()
with open(O / "arty_vivado.csv", "w", newline="") as f:
    c = csv.writer(f, lineterminator="\n"); c.writerows([("item", "value"), ("Clock", "clk25"), ("Required", "25.00 MHz, 40.00 ns"), ("Reached", f"{1000 / (40 - wns):.2f} MHz, {40 - wns:.2f} ns"), ("Margin, setup and hold", f"{wns:.2f} ns and {whs:.3f} ns"), ("LUT, logic and memory", f"{use('LUT as Logic')} and {use('LUT as Memory')}"), ("Flip-flops", use("Slice Registers")), ("Nets with routing errors", err), ("DRC and methodology violations", f"{bad('drc')} and {bad('methodology')}"), ("Result", "met" if met else "NOT met")])
(O / "arty_bitstream_sha256.txt").write_text(f"{h}  arty_a7_100t_top.bit\n", newline="\n")
ok = met and not err and not bad("drc") and "RESULT PASS" in (O / "gate_arty_routed.log").read_text(); print("ARTY VIVADO", "PASS" if ok else "FAIL"); sys.exit(not ok)
