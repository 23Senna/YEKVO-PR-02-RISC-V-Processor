#!/usr/bin/env python3
"""Check the report headings against the book: exact section names, book order, every task under its own section, every picture present."""
import csv, re, sys
from days import closing, day_of
from pathlib import Path
R = Path(__file__).resolve().parents[2]; O = list(csv.DictReader(open(R / "common/report/book_outline.csv", encoding="utf-8"))); bad = nsec = ntask = 0
T = {r["id"]: r for r in O}; order = {r["id"]: i for i, r in enumerate(O)}
for c in sys.argv[1:]:
    for f in ("REPORT.md", "REPORT.id.md"):
        cur = ""; last = -1; seen = []
        for n, l in enumerate((R / c / f).read_text(encoding="utf-8").splitlines(), 1):
            e = ""
            if m := re.match(r"# (?:Chapter|Bab) (\d+): (.*) \(PR-D\d\.(\d\d)\)$", l): e = "" if m[2] == T[m[1]]["title"] and c == f"CH{int(m[1]):02d}" == f"CH{m[3]}" else "chapter name"
            elif m := re.match(r"(##|###) ([\d.]+) (.*)", l):
                cur = m[2]; r = T.get(cur); nsec += 1
                if not r or r["title"] != m[3]: e = f"book says: {r and r['title']}"
                elif (len(m[1]) == 2) != (cur.count(".") == 1): e = "heading level"
                elif order[cur] <= last: e = "order"
                last = order.get(cur, last)
            elif m := re.match(r"#### ((?:NB|RTL|ISA|DOC|SYS|HDS|IP|ARCH|DBG|EVID|MODEL|FAIL|FPGA)\d+-\d+): (.*)", l):
                r = T.get(m[1]); ntask += 1; seen.append(m[1])
                if not r or r["title"] != m[2] or r["section"] != cur: e = f"book says: {r}"
            elif l.startswith("#") and not l.startswith("#### "): e = "heading format"
            if (m := re.match(r"!\[.*\]\((.*)\)$", l)) and not (R / m[1]).exists(): e = "missing picture"
            if e: bad += 1; print(f"{c}/{f}:{n} {l}\n   {e}")
        want = [r["id"] for r in O if r["kind"] == "task" and r["section"].startswith(f"{int(c[2:])}.")]
        if seen != want: bad += 1; print(c, f, "tasks missing or out of order:", [x for x in want if x not in seen] or seen)
cited = 0
for f, g in ((closing(day_of(sys.argv[1])) + ".md", "REPORT.md"), (closing(day_of(sys.argv[1])) + ".id.md", "REPORT.id.md")):
    have = {m for c in sys.argv[1:] for m in re.findall(r"^#+ (\d[\d.]+) ", (R / c / g).read_text(encoding="utf-8"), re.M)}
    for l in (R / "common/report" / f).read_text(encoding="utf-8").splitlines():
        for k in re.findall(r"(?<![\w.])(?:" + "|".join(str(int(c[2:])) for c in sys.argv[1:]) + r")(?:\.\d+){1,2}(?![\w.]*\d)", l) if l.startswith("|") else []:
            cited += 1
            if k not in have: bad += 1; print(f, "cites a section that is not in the report:", k)
print(f"WBS checklist: {cited} section references checked")
print(f"Book outline check: {nsec} section headings and {ntask} task headings in two languages, {bad} differences"); sys.exit(bad > 0)
