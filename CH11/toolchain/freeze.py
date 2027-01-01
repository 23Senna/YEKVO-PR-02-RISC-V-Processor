#!/usr/bin/env python3
"""Check that every RTL file of Chapters 4 to 10 is still the file released on Day 2. Writes evidence/CH11/frozen_sources.csv."""
import csv, hashlib, importlib.util, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; REV = "3e809d7"; s = importlib.util.spec_from_file_location("t", R / "CH11/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
h = lambda b: hashlib.sha256(b).hexdigest(); rows = []; git = ["git", "-c", "safe.directory=*", "-C", str(R)]
for p in sorted(x for c in range(4, 11) for x in (R / f"CH{c:02d}/rtl").glob("*.sv")):
    f = p.relative_to(R).as_posix(); old = h(subprocess.run([*git, "show", f"{REV}:{f}"], capture_output=True, check=True).stdout); new = h(p.read_bytes()); rows.append((f, "yes" if f in t.FROZEN else "no", old[:16], new[:16], "equal" if old == new else "CHANGED"))
with open(R / "evidence/CH11/frozen_sources.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["file", "used_by_core", "hash_day2_release", "hash_now", "result"]); c.writerows(rows)
bad = [r for r in rows if r[4] != "equal"] + [f for f in t.FROZEN if f not in {r[0] for r in rows}]; print(f"{len(rows)} files of Chapters 4 to 10 compared with revision {REV}, {sum(r[1] == 'yes' for r in rows)} used by the core, {len(bad)} changed", *bad); sys.exit(bool(bad))
