#!/usr/bin/env python3
"""Write the Day 1 summary page from task_status.csv. Usage: front.py CH00 CH01 ..."""
import csv, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; rows = list(csv.DictReader(open(R / "requirements/task_status.csv", encoding="utf-8"))); done = sys.argv[1:]
T = ["Reproducible baseline", "Bits Become Hardware", "Combinational Logic", "Sequential Logic", "Arithmetic Logic Unit", "Register File", "Instruction Encoding and Decode"]
o = ["# WBS 4-Day - Day 1 Report", "", "**Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)**", "", "| Item | Detail |", "|---|---|",
     "| Participant | PR-02 Bramantio |", "| Work packages | PR-D1.00 to PR-D1.06 |", "| Date | 29 December 2026 |", "| Tools | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |", "| Chapters in this report | " + ", ".join(done) + " |", "",
     "## Status", "", "| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "|---|---|---|---|---|---|"]
for i, t in enumerate(T):
    c = f"CH{i:02d}"; g = [r for r in rows if r["chapter"] == c]; ex = [r for r in g if r["type"] == "exercise"]; mp = [r["status"] for r in g if r["type"] == "mini-project"][0]
    f = R / f"evidence/{c}/defects.csv"; d = list(csv.DictReader(open(f))) if c in done and f.exists() else []
    n = sum(r["status"] == "PASS" for r in ex); k = sum(r["verdict"] == "DETECTED" for r in d)
    e = f"{n} of {len(ex)}" if ex else "No numbered exercises"; q = f"{k} of {len(d)}" if d else "-"
    conf = [r["status"] for r in g if r["type"] == "confidence"][0]
    o.append(f"| PR-D1.{i:02d} | {i}. {t} | {e} | {mp} | {q} | {conf} |")
gate = [r["status"] for r in rows if r["item"] == "Day 1 gate"][0]
o += ["", f"**Day 1 gate: {gate}.** Derive the components from their specifications and show a machine word activating the correct ALU operation.", "",
      "## How to read this report", "", "- PASS means the declared tests passed. It does not mean timing, FPGA or ASIC proof.",
      "- PASS-FAIL-PASS means the clean design passed, a deliberate defect made the test fail, and the repaired design passed again.",
      "- Confidence checks are OPEN because only the participant can answer them.",
      "- The reference models and the RTL come from the same workflow. The book treats such agreement as weaker evidence than a review by a second person, so an independent review is still open.", ""]
(R / "common/report").mkdir(exist_ok=True); (R / "common/report/front.md").write_text("\n".join(o), encoding="utf-8")
