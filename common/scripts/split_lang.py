#!/usr/bin/env python3
"""Write the English and the Indonesian report text from one source. Usage: split_lang.py CH00 ... closing
Source: common/report/src/<name>.md. <<english~indonesian>> gives the two versions; all other text is shared.
Headings, section names and status words stay in English in both."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
M = {"%R": "**Result: PASS.**", "%A": "<<**Answer.**~**Jawaban.**>>", "%D": "<<Deliberate defects, then repair:~Cacat yang disengaja, lalu diperbaiki:>>", "%P": "<<Predicted and committed before the run. ~Diprediksi dan di-commit sebelum pengujian. >>",
     "%S": "<<chosen inputs in two simulators, no lint warning, no latch~input terpilih di dua simulator, tanpa peringatan lint, tanpa latch>>"}
for n in sys.argv[1:]:
    t = (R / f"common/report/src/{n}.md").read_text(encoding="utf-8")
    for k, v in M.items(): t = t.replace(k, v)
    assert t.count("<<") == t.count(">>"), n
    for i, f in ((1, ".md"), (2, ".id.md")):
        s = re.sub(r"<<([^~]*?)~([^~]*?)>>", lambda m: m[i], t); assert "<<" not in s and "~" not in s, (n, re.findall(r".{30}[~<]{1,2}.{30}", s)[:3])
        (R / (f"common/report/{n}{f}" if n.startswith("closing") else f"{n}/REPORT{f}")).write_text(s, encoding="utf-8", newline="\n")
