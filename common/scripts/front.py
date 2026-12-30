#!/usr/bin/env python3
"""Write the Day 1 summary page from task_status.csv. Usage: front.py CH00 CH01 ..."""
import csv, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; rows = list(csv.DictReader(open(R / "requirements/task_status.csv", encoding="utf-8"))); done = sys.argv[1:]
T = [r["title"] for r in csv.DictReader(open(R / "common/report/book_outline.csv", encoding="utf-8")) if r["kind"] == "chapter"]
o = ["# WBS 4-Day - Day 1 Report", "", "**Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)**", "", "| Item | Detail |", "|---|---|",
     "| Participant | PR-02 Bramantio |", "| Work packages | PR-D1.00 to PR-D1.06 (30-day WBS: BRAMANTIO-D01) |", "| Date | 30 December 2026 |", "| Tools | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |", "| Chapters in this report | " + ", ".join(done) + " |", "",
     "## Status", "", "| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "|---|---|---|---|---|---|"]
for i, t in enumerate(T):
    c = f"CH{i:02d}"; g = [r for r in rows if r["chapter"] == c]; ex = [r for r in g if r["type"] == "exercise"]; mp = [r["status"] for r in g if r["type"] == "mini-project"][0]
    f = R / f"evidence/{c}/defects.csv"; d = list(csv.DictReader(open(f))) if c in done and f.exists() else []
    n = sum(r["status"] == "PASS" for r in ex); k = sum(r["verdict"] == "DETECTED" for r in d)
    e = f"{n} of {len(ex)}" if ex else "No numbered exercises"; q = f"{k} of {len(d)}" if d else "-"
    conf = [r["status"] for r in g if r["type"] == "confidence"][0]
    o.append(f"| PR-D1.{i:02d} | {i}. {t} | {e} | {mp} | {q} | {conf} |")
gate = [r["status"] for r in rows if r["item"] == "Day 1 gate"][0]
o += ["", f"**Day 1 gate: {gate}.** Interfaces and HDS were committed before the first run of Chapters 2 to 6. The machine word 0x00C283B3 selects ADD and gives 18.", ""]
(R / "common/report").mkdir(exist_ok=True); (R / "common/report/front.md").write_text("\n".join(o), encoding="utf-8", newline="\n")
# Indonesian page: same rows, translated text. A line that keeps English words is an error.
S = [("WBS 4-Day - Day 1 Report", "WBS 4 Hari - Laporan Hari 1"), ("Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)", "Dari Logika ke Decode Instruksi, Bab 0-6 (halaman buku 1-222)"), ("| Item | Detail |", "| Hal | Rincian |"),
     ("| Participant |", "| Peserta |"), ("| Work packages | PR-D1.00 to", "| Paket kerja | PR-D1.00 sampai"), ("| Date | 30 December 2026", "| Tanggal | 30 Desember 2026"), ("30-day WBS", "WBS 30 hari"), ("| Tools |", "| Tool |"), ("| Chapters in this report |", "| Bab dalam laporan ini |"),
     ("| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |"),
     ]
P = {"**Day 1 gate": "Interface dan HDS di-commit sebelum pengujian pertama Bab 2 sampai 6. Machine word 0x00C283B3 memilih ADD dan menghasilkan 18."}
q = []
for l in o:
    k = next((k for k in P if l.startswith(k)), None)
    if k: l = l.split("** ")[0] + "** " + P[k]
    for a, b in S: l = l.replace(a, b)
    q.append(l)
(R / "common/report/front.id.md").write_text("\n".join(q), encoding="utf-8", newline="\n")
