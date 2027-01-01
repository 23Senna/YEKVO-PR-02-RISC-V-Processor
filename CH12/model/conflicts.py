"""NB12-004 contradiction detector. It extracts comparable values, brings them to one format and reports both sources.
It never chooses which source is right."""
import re, sys
from itertools import combinations
from pathlib import Path
from intake import identity, read, write

def number(s):
    """0x00000080, 32'h0000_0080 and 128 are the same value."""
    s = s.replace("_", "").lower()
    if m := re.match(r"\d*'h([0-9a-f]+)$", s): return int(m[1], 16)
    return int(s, 0)
NUM = r"(\d*'h[0-9a-fA-F_]+|0x[0-9a-fA-F_]+|\d+)"
CLAIMS = {"reset address": [rf"[Rr]eset start address:? {NUM}", rf"reset start address changes from \S+ to {NUM}", rf"if \(!rst_ni\)\s+pc_q <= {NUM};", rf"\"first fetch address\", imem_addr, {NUM}"],
          "store strobe width": [rf"strobe width(?: shall be)? {NUM}", rf"\| mem_wstrb_o \| out \| {NUM} \|"]}

def extract(files):
    out = []
    for p in sorted(files):
        t = Path(p).read_text(encoding="utf-8"); rev = identity(t)["revision"]
        for claim, patterns in CLAIMS.items():
            for q in patterns:
                if m := re.search(q, t): out.append(dict(claim=claim, file=Path(p).name, revision=rev, line=t[:m.start(1)].count("\n") + 1, text=m[1], value=number(m[1]))); break
        if m := re.search(r"output logic \[(\d+):0\]\s+mem_wstrb_o", t): out.append(dict(claim="store strobe width", file=Path(p).name, revision=rev, line=t[:m.start()].count("\n") + 1, text=m[0].split("logic ")[1], value=int(m[1]) + 1))
    return out

def conflicts(claims):
    return [dict(claim=a["claim"], source_a=a["file"], revision_a=a["revision"], value_a=a["text"], source_b=b["file"], revision_b=b["revision"], value_b=b["text"], decision="open")
            for a, b in combinations(claims, 2) if a["claim"] == b["claim"] and a["value"] != b["value"]]

if __name__ == "__main__":
    here = Path(__file__).resolve().parents[1]; c = extract((here / "lab_pack").glob("*.txt")); k = conflicts(c); bad = 0
    got = {(x["claim"], x["source_a"], x["source_b"]) for x in k}; exp = {(r["claim"], r["source_a"], r["source_b"]) for r in read(here / "expected/conflicts.csv")}
    for x in sorted(exp - got): bad += 1; print("MISMATCH not reported:", *x)
    for x in sorted(got - exp): bad += 1; print("MISMATCH false conflict:", *x)
    for x in k:
        if x["decision"] != "open" or not (x["source_a"] and x["source_b"]): bad += 1; print("MISMATCH the detector chose a source:", x["claim"], x["source_a"], x["source_b"], x["decision"])
    if "-o" in sys.argv: write(k, sys.argv[-1], ("claim", "source_a", "revision_a", "value_a", "source_b", "revision_b", "value_b", "decision"))
    print(f"{'FAIL' if bad else 'PASS'} claims={len(c)} conflicts={len(k)}"); sys.exit(bad > 0)
