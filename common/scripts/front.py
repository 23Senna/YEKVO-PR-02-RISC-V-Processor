#!/usr/bin/env python3
"""Write the summary page of one day from task_status.csv. Usage: front.py CH00 CH01 ..."""
import csv, sys
from days import DAYS, day_of
from pathlib import Path
R = Path(__file__).resolve().parents[2]; rows = list(csv.DictReader(open(R / "requirements/task_status.csv", encoding="utf-8"))); done = sys.argv[1:]
day = day_of(done[0]); N = DAYS[day]
I = {1: dict(title="Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)", old="BRAMANTIO-D01", en="30 December 2026", id="30 Desember 2026", gate="Interfaces and HDS were committed before the first run of Chapters 2 to 6. The machine word 0x00C283B3 selects ADD and gives 18.", gid="Interface dan HDS di-commit sebelum pengujian pertama Bab 2 sampai 6. Machine word 0x00C283B3 memilih ADD dan menghasilkan 18."),
     2: dict(title="Instruction execution & memory, Chapters 7-10 (book pages 223-411)", old="BRAMANTIO-D02", en="31 December 2026", id="31 Desember 2026", gate="Contracts, predictions and RTL were committed before the first run of each chapter. Legal instructions give the expected registers and memory, deferred and illegal ones change nothing, and byte, halfword and word accesses are tested.", gid="Kontrak, prediksi, dan RTL di-commit sebelum pengujian pertama setiap bab. Instruksi yang sah menghasilkan register dan memori yang diharapkan, instruksi deferred dan ilegal tidak mengubah apa pun, dan akses byte, halfword, serta word sudah diuji."),
     3: dict(title="Whole core & pipeline foundation, Chapters 11-14 (book pages 412-588)", old="BRAMANTIO-D03", en="1 January 2027", id="1 Januari 2027", gate="Contracts, predictions, models and RTL were committed before the first run of each chapter. The single-cycle core, the multi-cycle core and the pipeline give the same architectural results for the programs that each of them supports. The pipeline of Chapter 14 does not handle hazards; that is Chapter 15 and 16.", gid="Kontrak, prediksi, model, dan RTL di-commit sebelum pengujian pertama setiap bab. Core single-cycle, core multi-cycle, dan pipeline memberikan hasil arsitektural yang sama untuk program yang didukung masing-masing. Pipeline Bab 14 tidak menangani hazard; itu adalah Bab 15 dan 16."),
     4: dict(title="Hazards to FPGA SoC, Chapters 15-18 (book pages 589-730)", old="BRAMANTIO-D04", en="2 January 2027", id="2 Januari 2027", gate="Contracts, predictions, models and RTL were committed before the first run of each chapter.", gid="Kontrak, prediksi, model, dan RTL di-commit sebelum pengujian pertama setiap bab.")}[day]
T = [r["title"] for r in csv.DictReader(open(R / "common/report/book_outline.csv", encoding="utf-8")) if r["kind"] == "chapter"]
o = [f"# WBS 4-Day - Day {day} Report", "", f"**{I['title']}**", "", "| Item | Detail |", "|---|---|",
     "| Participant | PR-02 Bramantio |", f"| Work packages | PR-D{day}.{N[0]:02d} to PR-D{day}.{N[-1]:02d} (30-day WBS: {I['old']}) |", f"| Date | {I['en']} |", "| Tools | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |", "| Chapters in this report | " + ", ".join(done) + " |", "",
     "## Status", "", "| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "|---|---|---|---|---|---|"]
for i in N:
    t = T[i]
    c = f"CH{i:02d}"; g = [r for r in rows if r["chapter"] == c]; ex = [r for r in g if r["type"] == "exercise"]; mp = next((r["status"] for r in g if r["type"] == "mini-project"), "-")
    f = R / f"evidence/{c}/defects.csv"; d = list(csv.DictReader(open(f))) if c in done and f.exists() else []
    n = sum(r["status"] == "PASS" for r in ex); k = sum(r["verdict"] == "DETECTED" for r in d)
    e = f"{n} of {len(ex)}" if ex else "No numbered exercises"; q = f"{k} of {len(d)}" if d else "-"
    conf = [r["status"] for r in g if r["type"] == "confidence"][0]
    o.append(f"| PR-D{day}.{i:02d} | {i}. {t} | {e} | {mp} | {q} | {conf} |")
gate = [r["status"] for r in rows if r["item"] == f"Day {day} gate"][0]
o += ["", f"**Day {day} gate: {gate}.** {I['gate']}", ""]
(R / "common/report").mkdir(exist_ok=True); (R / "common/report/front.md").write_text("\n".join(o), encoding="utf-8", newline="\n")
# Indonesian page: same rows, translated text. The two title lines stay in English. A line that keeps English words is an error.
S = [("| Item | Detail |", "| Hal | Rincian |"),
     ("| Participant |", "| Peserta |"), (f"| Work packages | PR-D{day}.{N[0]:02d} to", f"| Paket kerja | PR-D{day}.{N[0]:02d} sampai"), (f"| Date | {I['en']}", f"| Tanggal | {I['id']}"), ("30-day WBS", "WBS 30 hari"), ("| Tools |", "| Tool |"), ("| Chapters in this report |", "| Bab dalam laporan ini |"),
     ("| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |", "| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |"),
     ]
P = {f"**Day {day} gate": I["gid"]}
q = []
for l in o:
    k = next((k for k in P if l.startswith(k)), None)
    if k: l = l.split("** ")[0] + "** " + P[k]
    for a, b in S: l = l.replace(a, b)
    q.append(l)
(R / "common/report/front.id.md").write_text("\n".join(q), encoding="utf-8", newline="\n")
