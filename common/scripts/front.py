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
o += ["", f"**Day 1 gate: {gate}.** Derive the components from their specifications and show a machine word activating the correct ALU operation.", "",
      "## How to read this report", "", "- Section and exercise names are exactly those of the book, and each exercise is under the section that assigns it. Sections that are only for reading are not listed.", "- PASS means the declared tests passed. It does not mean timing, FPGA or ASIC proof.",
      "- PASS-FAIL-PASS means the clean design passed, a deliberate defect made the test fail, and the repaired design passed again.",
      "- Confidence checks are OPEN because only the participant can answer them.",
      "- The reference models and the RTL come from the same workflow. The book treats such agreement as weaker evidence than a review by a second person, so an independent review is still open.", ""]
(R / "common/report").mkdir(exist_ok=True); (R / "common/report/front.md").write_text("\n".join(o), encoding="utf-8", newline="\n")
# Indonesian page: same rows, translated text. A line that keeps English words is an error.
S = [("WBS 4-Day - Day 1 Report", "WBS 4 Hari - Laporan Hari 1"), ("Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)", "Dari Logika ke Decode Instruksi, Bab 0-6 (halaman buku 1-222)"), ("| Item | Detail |", "| Hal | Rincian |"),
     ("| Participant |", "| Peserta |"), ("| Work packages | PR-D1.00 to", "| Paket kerja | PR-D1.00 sampai"), ("| Date | 30 December 2026", "| Tanggal | 30 Desember 2026"), ("30-day WBS", "WBS 30 hari"), ("| Tools |", "| Tool |"), ("| Chapters in this report |", "| Bab dalam laporan ini |"),
     ("| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |"),
     ("No numbered exercises", "Tidak ada latihan bernomor"), (" of ", " dari "), ("| OPEN |", "| TERBUKA |"), ("TESTS PASS, PARTICIPANT CHECK OPEN", "PENGUJIAN LULUS, PEMERIKSAAN PESERTA TERBUKA"), ("Day 1 gate", "Gate Hari 1")]
P = {"**Day 1 gate": "Menurunkan komponen dari spesifikasinya dan menunjukkan machine word yang mengaktifkan operasi ALU yang benar.", "## How": "## Cara membaca laporan ini", "- Section and": "- Nama bagian dan latihan sama persis dengan buku, dan setiap latihan berada di bawah bagian yang menugaskannya. Bagian yang hanya untuk dibaca tidak dicantumkan.", "- PASS means": "- PASS berarti pengujian yang ditentukan lulus. PASS tidak berarti bukti timing, FPGA, atau ASIC.",
     "- PASS-FAIL-PASS": "- PASS-FAIL-PASS berarti desain yang benar lulus, cacat yang disengaja membuat pengujian gagal, dan desain yang diperbaiki lulus kembali.", "- Confidence": "- Confidence check berstatus TERBUKA karena hanya peserta yang dapat menjawabnya.",
     "- The reference": "- Model acuan dan RTL berasal dari alur kerja yang sama. Buku menganggap kecocokan seperti ini lebih lemah daripada peninjauan oleh orang kedua, sehingga peninjauan independen masih terbuka.\n- Tangkapan layar adalah output asli dari tool, sehingga teks di dalam gambar tetap berbahasa Inggris."}
q = []
for l in o:
    k = next((k for k in P if l.startswith(k)), None)
    if k and not k.startswith("**"): q.append(P[k]); continue
    if k: l = l.split("** ")[0] + "** " + P[k]
    for a, b in ([(" of ", " dari ")] if l.startswith("| PR-") else []) + S:
        if a != " of " or l.startswith("| PR-"): l = l.replace(a, b)
    q.append(l)
(R / "common/report/front.id.md").write_text("\n".join(q), encoding="utf-8", newline="\n")
