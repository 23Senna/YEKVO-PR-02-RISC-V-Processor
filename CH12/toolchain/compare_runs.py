"""SYS12-003: is a repeated run the same as the recorded one? Criterion, fixed before the run: every row of the result and defect tables,
every source hash and every RTL trace must be equal. Run time, host name and folder may differ. Usage: compare_runs.py RECORDED NEW [OUT.csv]"""
import hashlib, sys
from pathlib import Path
a, b = map(Path, sys.argv[1:3]); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "missing"
files = ["results.csv", "defects.csv", "source_hashes.txt", *sorted(p.name for p in a.glob("trace_*_rtl.csv"))]; rows = [(f, sha(a / f), sha(b / f)) for f in files]
bad = [r for r in rows if r[1] != r[2] or r[1] == "missing"]
for r in bad: print("MISMATCH", *r)
if len(sys.argv) > 3: Path(sys.argv[3]).write_text("file,recorded_sha256,repeated_sha256,equal\n" + "".join(f"{f},{x[:16]},{y[:16]},{'yes' if x == y else 'no'}\n" for f, x, y in rows), newline="\n")
print(f"{'FAIL' if bad or len(rows) < 4 else 'PASS'} files compared={len(rows)} different={len(bad)}"); sys.exit(bool(bad) or len(rows) < 4)
