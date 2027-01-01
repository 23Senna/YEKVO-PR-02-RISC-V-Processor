"""NB12-001 controlled intake: one row per file with a local ID, size, hash and the identity fields that the file itself states.
A field that is not stated is written as 'unknown'. Nothing is guessed from the file name."""
import csv, hashlib, re, sys
from pathlib import Path
COLUMNS = ("id", "file", "title", "bytes", "sha256", "revision", "date", "status", "freshness")
FIELDS = ("Title", "Revision", "Date", "Status", "Replaces")

def identity(text):
    """Stated fields, as 'Name: value' lines or as rows of a two-column table."""
    o = {}
    for f in FIELDS:
        m = re.search(rf"^(?:\| *)?{f} *(?::|\|) *(.+?) *\|?$", text, re.M)
        o[f.lower()] = m[1].strip() if m else "unknown"
    if o["title"] == "unknown" and (m := re.match(r"# (.+)", text)): o["title"] = m[1]
    if o["revision"] == "unknown" and (m := re.search(r"^source revision: (\w+)", text, re.M)): o["revision"] = m[1]
    return o

def freshness(row, rows):
    """Current only when the file states an approved state and no registered file replaces it."""
    for o in rows:
        if o is row: break
        if o["sha256"] == row["sha256"]: return "copy of " + o["id"]
    if any(o["replaces"] == f"{row['title']} {row['revision']}" for o in rows): return "superseded"
    s = row["status"].lower()
    if s.startswith("proposed"): return "candidate"
    return "current" if s in ("approved", "released") and row["revision"] != "unknown" else "unknown"

def inventory(files, root, prefix="DOC"):
    rows = []
    for n, p in enumerate(sorted(files), 1):
        b = Path(p).read_bytes(); i = identity(b.decode("utf-8", "replace"))
        rows.append(dict(i, id=f"{prefix}-{n:03d}", file=Path(p).relative_to(root).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))
    for r in rows: r["freshness"] = freshness(r, rows)
    return rows

def write(rows, path, columns=COLUMNS):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, columns, extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(rows)

def read(path): return list(csv.DictReader(open(path, encoding="utf-8")))

if __name__ == "__main__":
    here = Path(__file__).resolve().parents[1]; files = list((here / "lab_pack").glob("*.txt")); rows = inventory(files, here / "lab_pack", "LP"); bad = 0
    exp = {r["file"]: r for r in read(here / "expected/inventory.csv")}
    def check(ok, what):
        global bad
        if not ok: bad += 1; print("MISMATCH", what)
    check(len(rows) == len(files) == len(exp), f"rows={len(rows)} files={len(files)} expected={len(exp)}"); check(len({r["id"] for r in rows}) == len(rows), "local IDs are not unique")
    for r in rows:
        for k in ("revision", "status", "freshness"): check(r[k] == exp[r["file"]][k], f"file={r['file']} field={k} expected={exp[r['file']][k]} actual={r[k]}")
    if "-o" in sys.argv: write(rows, sys.argv[-1])
    print(f"{'FAIL' if bad else 'PASS'} files={len(rows)} unknown_revision={sum(r['revision'] == 'unknown' for r in rows)} current={sum(r['freshness'] == 'current' for r in rows)}"); sys.exit(bad > 0)
