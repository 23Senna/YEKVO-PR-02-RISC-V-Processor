"""Checks the written documents of Chapter 12. Every table row with the columns Kind, Source and Anchor is a claim:
fact = the anchor text must be in the named source; inference and recommendation = the source must exist; gap = no source may be named."""
import gzip, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; PDK = Path("/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_sram")
KINDS = ("fact", "inference", "recommendation", "gap")

def source(name):
    p = PDK / name[4:] if name.startswith("PDK:") else ROOT / name
    if not p.is_file(): return None
    return gzip.open(p, "rt", errors="replace").read() if p.suffix == ".gz" else p.read_text(encoding="utf-8", errors="replace")

def claims(path):
    head = None
    for n, l in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not l.startswith("|"): head = None; continue
        c = [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", l)[1:-1]]
        if head is None: head = c
        elif {"Kind", "Source", "Anchor"} <= set(head) and not set(l) <= set("|-"): yield n, dict(zip(head, c))

def check(path):
    bad = []; count = dict.fromkeys(KINDS, 0); squeeze = lambda s: re.sub(r"\s+", " ", s)
    for n, c in claims(path):
        k = c["Kind"]; where = f"{Path(path).name}:{n}"
        if k not in KINDS: bad.append(f"{where} kind is not stated: {k}"); continue
        count[k] += 1; t = None if c["Source"] in ("", "-") else source(c["Source"])
        if k == "gap":
            if c["Source"] not in ("", "-"): bad.append(f"{where} a gap names a source")
        elif t is None: bad.append(f"{where} source not found: {c['Source']}")
        elif k == "fact" and (not c["Anchor"] or squeeze(c["Anchor"]) not in squeeze(t)): bad.append(f"{where} not in {c['Source']}: {c['Anchor']}")
    return count, bad

if __name__ == "__main__":
    total = 0; wrong = 0
    for a in sys.argv[1:]:
        for p in sorted(ROOT.glob(a)):
            count, bad = check(p); total += sum(count.values()); wrong += len(bad); print(p.name + ":", ", ".join(f"{v} {k}" for k, v in count.items()))
            for b in bad: print("MISMATCH", b)
    if total == 0: wrong += 1; print("MISMATCH no claims found")
    print(f"{'FAIL' if wrong else 'PASS'} claims={total} without provenance={wrong}"); sys.exit(wrong > 0)
