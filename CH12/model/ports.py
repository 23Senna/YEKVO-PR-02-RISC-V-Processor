"""Compares every interface table of the project (Chapters 2 to 11) and the port list of book section 11.4.2 with the RTL. Both sources are named; none is chosen."""
import re, sys
from pathlib import Path
from intake import read, write
ROOT = Path(__file__).resolve().parents[2]

def rtl_ports(text):
    """{module: {port: (direction, width)}}; the width is a number, or the text of a parameter expression."""
    out = {}; text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)   # comments may hold commas and brackets
    for m in re.finditer(r"^module (\w+)\s*(?:#\s*\(.*?\)\s*)?\((.*?)\);", text, re.M | re.S):
        cur = None; P = out[m[1]] = {}
        for part in m[2].split(","):
            if q := re.match(r"\s*(?:(input|output)\s+)?(?:(?:logic|wire)\s*)?(\[[^\]]+\])?\s*(\w+)\s*$", part):
                if q[1]: r = re.match(r"\[(\d+):0\]$", q[2] or "[0:0]"); cur = (q[1][:-3] if q[1] == "input" else "out", int(r[1]) + 1 if r else q[2])
                P[q[3]] = cur
    return out

def table_ports(text):
    """(module, port, direction, width) from the Markdown tables. A width that is not a plain number is 'not a number'."""
    cur = None; out = []
    for l in text.splitlines():
        if m := re.match(r"## `?(\w+)", l): cur = m[1]
        c = [x.strip() for x in l.strip("| ").split("|")]
        if not l.startswith("|") or "Direction" in c or set(l) <= set("|- "): continue
        if len(c) == 5: mod, c = c[0], c[1:]
        elif len(c) == 4: mod = cur
        else: continue
        names = [x.strip() for x in c[0].split(",")]; d = [x.strip() for x in c[1].split(",")]; w = [x.strip() for x in c[2].split(",")]
        if not all(re.fullmatch(r"\w+_(?:i|o|ni)", x) for x in names): continue
        for i, x in enumerate(names): out.append((mod, x, d[i] if len(d) == len(names) else d[0], w[i] if len(w) == len(names) else w[0] if len(w) == 1 else "-"))
    return out

def compare(tables, rtl):
    """tables: (source, module, port, direction, width). Returns (rows compared, differences)."""
    n = 0; diff = []
    for src, mod, port, d, w in tables:
        if mod not in rtl: continue
        if port not in rtl[mod]: diff.append(dict(source_a=src, module=mod, port=port, value_a=f"{d} {w}", source_b="RTL", value_b="no such port")); continue
        rd, rw = rtl[mod][port]; m = re.fullmatch(r"\d+", w)
        if d != rd or m and isinstance(rw, int) and int(w) != rw: diff.append(dict(source_a=src, module=mod, port=port, value_a=f"{d} {w}", source_b="RTL", value_b=f"{rd} {rw}"))
        n += 1
    return n, diff

if __name__ == "__main__":
    rtl = {}
    for p in sorted(ROOT.glob("CH*/rtl/*.sv")): rtl.update(rtl_ports(p.read_text()))
    T = [(p.name, *q) for p in sorted((ROOT / "requirements/interfaces").glob("CH*_interfaces.md")) if p.name < "CH12" for q in table_ports(p.read_text(encoding="utf-8"))]
    n, diff = compare(T, rtl); B = [("book section 11.4.2", "edurv32_singlecycle_core", r["port"], r["direction"], r["width"]) for r in read(ROOT / "CH12/sources/book_11_4_2_ports.csv")]; nb, db = compare(B, rtl)
    for d in diff + db: print("DIFFERENCE", *d.values())
    if "-o" in sys.argv: write(diff + db, sys.argv[-1], ("source_a", "module", "port", "value_a", "source_b", "value_b"))
    bad = bool(diff) or n < 200 or nb != 21 or len(db) != 4   # 4 differences were predicted from reading the book page
    print(f"{'FAIL' if bad else 'PASS'} project ports compared={n} differences={len(diff)}; book ports compared={nb} differences={len(db)}"); sys.exit(bad)
