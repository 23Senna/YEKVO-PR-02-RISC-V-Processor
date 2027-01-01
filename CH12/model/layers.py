"""NB12-002 authority-layer classifier. It reads the content only. The file name and its extension are not an input."""
import re, sys
from collections import Counter
from pathlib import Path
from intake import read, write
LAYER = {1: "Normative", 2: "Project", 3: "Executable", 4: "Implementation", 5: "Evidence"}
# (layer, family, pattern, weight). A signature is a feature of the content that one kind of document has.
SIGNATURES = [
    (1, "external rule", r"^Every implementation must", 3), (1, "external rule", r"^Source: public .*specification", 2),
    (2, "controlled document", r"^Owner: ", 1), (2, "controlled document", r"^(?:\| *)?Status *[:|]", 1), (2, "requirement", r"\bshall\b", 2), (2, "decision", r"^(?:\| *)?Decision *[:|]", 3),
    (2, "architecture", r"^Responsibility of each part", 3), (2, "interface", r"^\| Port \| Direction \| Width", 3), (2, "block drawing", r"^digraph ", 2),
    (3, "reference model", r"^def \w+\(", 3), (3, "assertion", r"assert property", 3), (3, "expected result", r"expect_eq\(", 3), (3, "golden vector", r"^[01]{5}$|^(?:[0-9a-f]{8} ){2}[01]{5} ", 3),
    (4, "RTL", r"^module \w+", 3), (4, "RTL", r"always_ff", 1), (4, "firmware", r"^\s*\.globl", 3),
    (5, "log", r"^=== .* \| (?:PASS|FAIL)$", 3), (5, "log", r"^source revision: ", 2), (5, "coverage", r"bins hit|bins_hit", 3), (5, "tool report", r"Printing statistics", 3), (5, "waveform", r"\$enddefinitions", 3)]

def classify(text):
    score = Counter(); why = {}; fam = {}
    for layer, family, pattern, weight in SIGNATURES:
        if m := re.search(pattern, text, re.M):
            score[layer] += weight; why.setdefault(layer, []).append(m[0].strip()[:40])
            if weight > fam.get(layer, ("", 0))[1]: fam[layer] = (family, weight)
    if not score: return dict(layer=0, name="unknown", family="unknown", reason="no known signature", confidence="none")
    order = score.most_common(); layer, best = order[0]; second = order[1][1] if len(order) > 1 else 0
    return dict(layer=layer, name=LAYER[layer], family=fam[layer][0], reason="; ".join(why[layer]), confidence="high" if best >= 3 and best - second >= 2 else "medium" if best > second else "low")

if __name__ == "__main__":
    here = Path(__file__).resolve().parents[1]; exp = {r["file"]: r for r in read(here / "expected/layers.csv")}; rows = []; bad = 0
    for p in sorted((here / "lab_pack").glob("*.txt")):
        r = dict(file=p.name, **classify(p.read_text(encoding="utf-8"))); rows.append(r); e = int(exp[p.name]["layer"])
        if r["layer"] != e: bad += 1; print(f"MISMATCH file={p.name} layer expected={e} actual={r['layer']} reason={r['reason']}")
    if "-o" in sys.argv: write(rows, sys.argv[-1], ("file", "layer", "name", "family", "reason", "confidence"))
    print(f"{'FAIL' if bad else 'PASS'} classified={len(rows)} per layer: " + ", ".join(f"{LAYER[k]} {sum(r['layer'] == k for r in rows)}" for k in LAYER)); sys.exit(bad > 0)
