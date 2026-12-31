#!/usr/bin/env python3
"""Check that each Indonesian report has the same lines, numbers, codes and pictures as the English one. Usage: check_id.py CH00 ..."""
import re, sys
from days import closing, day_of
from pathlib import Path
R = Path(__file__).resolve().parents[2]; bad = n = 0
def tokens(l):
    l = re.sub(r"(?<=\d)[.,](?=\d)", "", l)                       # 65,536 and 65.536 are the same number
    return sorted(re.findall(r"\b(?:0x)?[0-9A-F]*\d[0-9A-F]*\b|\bx\d+\b|\bPASS\b|\bFAIL\b|\b[FD]{4,}\w*|\]\(.*\)$|\{\{.*\}\}|`[^`]+`|ADR-\S+?\d{3}|[\w/]+\.(?:md|csv|log|txt)", l))
for e in [R / c / "REPORT.md" for c in sys.argv[1:]] + [R / f"common/report/{closing(day_of(sys.argv[1]))}.md"]:
    if not e.exists(): continue
    a = e.read_text(encoding="utf-8").splitlines(); b = e.with_name(e.stem + ".id.md").read_text(encoding="utf-8").splitlines()
    if len(a) != len(b): bad += 1; print(e, "line count", len(a), len(b))
    for i, (x, y) in enumerate(zip(a, b), 1):
        n += 1
        if x.startswith("#") and x != y or re.search(r"\b(TERBUKA|BELUM DIJALANKAN|LULUS|usulan)\b", y): bad += 1; print(f"heading or status not in English: {e.parent.name}/{e.name}:{i} {y}")
        if tokens(x) != tokens(y) or x.count("|") != y.count("|"): bad += 1; print(f"{e.parent.name}/{e.name}:{i}\n  EN {x}\n  ID {y}")
print(f"Indonesian check: {n} lines compared, {bad} differences"); sys.exit(bad > 0)
