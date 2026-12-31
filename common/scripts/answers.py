#!/usr/bin/env python3
"""Collect the written answers of a chapter from its English report: ISA exercises and the root-cause record. Usage: answers.py CH07 ..."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
for c in sys.argv[1:]:
    L = (R / c / "REPORT.md").read_text(encoding="utf-8").splitlines(); out = [f"# {c} written answers", ""]; keep = False
    for l in L:
        if l.startswith("#"):
            keep = bool(re.match(r"#+ (ISA\d+-\d+|\d+\.\d+\.\d+ .*Root[ -]Cause)", l))
            if keep: out += ["## " + l.lstrip("# "), ""]; continue
        if keep and not l.startswith("!["): out.append(l)
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"
    (R / c / "answers.md").write_text(t, encoding="utf-8", newline="\n"); print(c, len(re.findall("^## ", t, re.M)), "answers")
