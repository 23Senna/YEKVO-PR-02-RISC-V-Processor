#!/usr/bin/env python3
"""SHA256 of the release files of Day 4. release.py writes final/release_manifest.csv, release.py --check compares. Line ends of text files are ignored."""
import csv, hashlib, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; out = R / "final/release_manifest.csv"
G = {"P0": ["CH17/docs/package_manifest.csv", "requirements/interfaces/CH17_interfaces.md", "evidence/CH17/results.csv", "evidence/CH17/defects.csv", "evidence/CH17/regression.log"], "P1": ["CH18/config/*", "CH18/rtl/*", "CH18/fpga/*", "CH18/sw/*", "CH18/docs/*.csv", "evidence/CH18/results.csv", "evidence/CH18/defects.csv", "evidence/CH18/regression.log", "evidence/CH18/fpga/*"], "Day 4": ["evidence/DAY4/*", "evidence/CH15/results.csv", "evidence/CH16/results.csv", "final/*ledger.csv", "final/claims.csv", "final/demonstration.md"]}
H = {p.relative_to(R).as_posix(): (k, hashlib.sha256(p.read_bytes() if p.suffix == ".bit" else p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()) for k, L in G.items() for g in L for p in sorted(R.glob(g)) if p.is_file()}
if "--check" in sys.argv: old = {q["file"]: q["sha256"] for q in csv.DictReader(open(out))}; bad = sorted(f for f in set(old) | set(H) if old.get(f) != H.get(f, (0, 0))[1]); print(f"{len(old)} files, {len(bad)} different", *bad[:5], sep="\n"); sys.exit(bool(bad))
with open(out, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["part", "file", "sha256"]); c.writerows((k, p, h) for p, (k, h) in H.items())
print(f"{len(H)} files written")
