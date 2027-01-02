#!/usr/bin/env python3
"""EVID17-001: checksums of everything that belongs to the processor package (architecture, models, RTL, tests, programs, results). --check compares instead of writing. Line ends are ignored."""
import csv, hashlib, importlib.util, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; s = importlib.util.spec_from_file_location("t", R / "CH17/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); out = R / "CH17/docs/package_manifest.csv"
G = {"architecture": ["CH17/docs/*", "CH17/selected_hds/*", "requirements/hds/HDS-CH1[4-7].md", "requirements/interfaces/CH17_interfaces.md", "requirements/adr/ADR-CH1[4-7]-*.md"], "RTL": t.SRC, "model": ["CH11/model/*.py", "CH14/model/*.py", "CH15/model/*.py", "CH16/model/*.py", "CH17/model/*.py"], "test": [*t.TB, *t.RT, *t.SVA, "CH17/tests.py", "CH17/toolchain/*", "common/scripts/run.py"], "program": ["CH17/programs/*"],
     "prediction": ["CH17/predictions.md", "CH17/expected/*"], "result": ["evidence/CH17/*.csv"]}
H = {}; [H.setdefault(p.relative_to(R).as_posix(), (k, hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest())) for k, L in G.items() for g in L for p in sorted(R.glob(g)) if p.is_file() and p != out]
if "--check" in sys.argv: old = {q["file"]: q["sha256"] for q in csv.DictReader(open(out))}; bad = sorted(f for f in set(old) | set(H) if old.get(f) != H.get(f, (0, 0))[1]); print(f"{len(old)} files, {len(bad)} different", *bad[:5], sep="\n"); sys.exit(bool(bad))
with open(out, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["part", "file", "sha256"]); c.writerows((k, p, h) for p, (k, h) in H.items())
print(f"{len(H)} files written")
