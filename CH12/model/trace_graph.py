"""NB12-003 traceability graph. explicit = a file states the link and the quoted text is found there. inferred = an engineer's conclusion. missing = an open link."""
import sys
from collections import defaultdict
from pathlib import Path
from intake import read
from provenance import source
KIND = ("explicit", "inferred", "missing"); START = "Need:"; END = "Evidence:"

def load(path): return read(path)
def nodes(edges): return list(dict.fromkeys(x for e in edges for x in (e["from"], e["to"])))

def verify(edges):
    bad = []
    for e in edges:
        k = e["kind"]; t = source(e["source"]) if e["source"] else None; l = f"{e['from']} -> {e['to']}"
        if k not in KIND: bad.append(f"kind is not stated: {l}")
        elif k == "explicit" and (t is None or e["anchor"] not in t): bad.append(f"explicit link without its text: {l}")
        elif k == "missing" and e["source"]: bad.append(f"missing link names a source: {l}")
    return bad

def paths(edges, start=START, end=END):
    """All complete paths from a need to evidence. A missing link is never used."""
    nxt = defaultdict(list)
    for e in edges:
        if e["kind"] != "missing": nxt[e["from"]].append(e["to"])
    out = []; todo = [[n] for n in nodes(edges) if n.startswith(start)]
    while todo:
        p = todo.pop()
        if p[-1].startswith(end): out.append(p); continue
        todo += [p + [n] for n in nxt[p[-1]] if n not in p]
    return sorted(out)

def dot(edges):
    style = {"explicit": "solid", "inferred": "dashed", "missing": "dotted"}; q = lambda s: '"' + s.replace(": ", ":\\n", 1) + '"'
    return "digraph trace {\n  rankdir=LR; nodesep=0.25; ranksep=0.45; node [shape=box, fontname=\"Liberation Serif\", fontsize=12]; edge [fontname=\"Liberation Serif\", fontsize=10];\n" + "".join(f"  {q(e['from'])} -> {q(e['to'])} [style={style[e['kind']]}, label=\"{e['relation']}{'' if e['kind'] == 'explicit' else ' (' + e['kind'] + ')'}\"];\n" for e in edges) + "}\n"

if __name__ == "__main__":
    here = Path(__file__).resolve().parents[1]; E = load(here / "docs/trace_edges.csv"); bad = verify(E); p = paths(E); miss = [e for e in E if e["kind"] == "missing"]
    if not p: bad.append("no complete path from need to evidence")
    if len(miss) != 2: bad.append(f"open links expected=2 actual={len(miss)}")
    for b in bad: print("MISMATCH", b)
    if "-o" in sys.argv: Path(sys.argv[-1]).write_text(dot(E), newline="\n")
    print(f"{'FAIL' if bad else 'PASS'} nodes={len(nodes(E))} explicit={sum(e['kind'] == 'explicit' for e in E)} inferred={sum(e['kind'] == 'inferred' for e in E)} missing={len(miss)} complete paths={len(p)}"); sys.exit(bool(bad))
