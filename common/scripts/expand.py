#!/usr/bin/env python3
"""Fill exact book titles into a report source. '### @13.1.2' and '#### @NB13-001' -> heading with the title of book_outline.csv. Usage: expand.py draft.md common/report/src/CHxx.md"""
import csv, re, sys
T = {r["id"]: r["title"] for r in csv.DictReader(open("common/report/book_outline.csv", encoding="utf-8"))}
s = open(sys.argv[1], encoding="utf-8").read()
s = re.sub(r"^(#+) @(\S+)$", lambda m: f"{m[1]} {m[2]}{':' if '-' in m[2] else ''} {T[m[2]]}", s, flags=re.M)
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(s)
