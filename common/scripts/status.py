#!/usr/bin/env python3
"""Update requirements/task_status.csv. Usage: status.py CH01 [ID=STATUS ...]
Marks a chapter's exercises and mini-project PASS (evidence recorded); confidence checks stay OPEN for the participant."""
import csv, sys
from pathlib import Path
p = Path(__file__).resolve().parents[2] / "requirements/task_status.csv"
rows = list(csv.DictReader(open(p, encoding="utf-8"))); ch = sys.argv[1]; ov = dict(a.split("=", 1) for a in sys.argv[2:])
for r in rows:
    if r["chapter"] == ch: r["status"] = ov.get(r["item"], "OPEN" if r["type"] == "confidence" else "PASS"); r["evidence"] = f"{ch}/confidence_check.md" if r["type"] == "confidence" else f"{ch}/ and evidence/{ch}/"
    elif r["item"] in ov: r["status"] = ov[r["item"]]
with open(p, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(ch, {s: sum(r["status"] == s and r["chapter"] == ch for r in rows) for s in {r["status"] for r in rows if r["chapter"] == ch}})
