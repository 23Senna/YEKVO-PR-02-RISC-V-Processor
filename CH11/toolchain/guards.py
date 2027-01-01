#!/usr/bin/env python3
"""Two single changes that cannot be seen at the core boundary, because a second guard blocks the same store. Expected: the campaign programs still pass."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
import importlib.util, run
s = importlib.util.spec_from_file_location("t", run.ROOT / "CH11/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); T = next(x for x in t.TESTS if x["id"] == "RTL11-005"); ok = True
for mu in (t.m("only the core gate removed", "= accept && write_raw", "= write_raw"), t.m("only the alignment guard removed", "supported_i && is_store_i && aligned", "supported_i && is_store_i", t.PATH)):
    v = run.simulate("CH11", dict(T, keep=[]), "icarus", mu)["verdict"]; ok &= v == "PASS"; print(f"store path, {mu['name']}: {v}")
print("2 single changes are hidden by the other guard; both guards together are tested as a defect" if ok else "unexpected result"); sys.exit(not ok)
