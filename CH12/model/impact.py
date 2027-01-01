"""DOC12-005 change impact. The scan finds every project file that uses the write-back selector. Each one must be in the impact matrix."""
import re, sys
from pathlib import Path
from intake import read
ROOT = Path(__file__).resolve().parents[2]
USES = re.compile(r"wb_sel|wb_select|WB_SEL|[Ww]rite-back code")
WHERE = ("CH*/rtl/*.sv", "CH*/tb/*.sv", "CH*/sva/*.sv", "CH*/model/*.py", "CH*/toolchain/*.py", "CH*/notebook/*.py", "CH*/tests.py", "CH*/predictions.md", "requirements/*/*.md")
EXCLUDE = re.compile(r"CH1[2-9]/|CH1[2-9][_.-]")   # documents written after the frozen baseline of Chapter 11

def users(): return sorted({p.relative_to(ROOT).as_posix() for g in WHERE for p in ROOT.glob(g) if USES.search(p.read_text(encoding="utf-8")) and not EXCLUDE.search(p.relative_to(ROOT).as_posix())})

if __name__ == "__main__":
    M = {r["artifact"]: r for r in read(ROOT / "CH12/docs/impact_matrix.csv")}; U = users(); bad = 0
    for u in U:
        if u not in M: bad += 1; print("MISMATCH affected file is not in the impact matrix:", u)
    for a, r in M.items():
        if not (ROOT / a).exists(): bad += 1; print("MISMATCH matrix names a file that does not exist:", a)
        if r["action"] not in ("change", "retest", "review"): bad += 1; print("MISMATCH no action for", a)
    print(f"{'FAIL' if bad else 'PASS'} files that use the selector={len(U)} matrix rows={len(M)} change={sum(r['action'] == 'change' for r in M.values())}"); sys.exit(bad > 0)
