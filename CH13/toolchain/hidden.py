#!/usr/bin/env python3
"""Two defects that a commit comparison alone cannot see. Expected: with every check except the commit comparison removed, the programs still pass."""
import importlib.util, re, sys, tempfile, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
import run
s = importlib.util.spec_from_file_location("t", run.ROOT / "CH13/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); T = dict(next(x for x in t.TESTS if x["id"] == "RTL13-005 Seeds"), keep=[]); tb = t.B + "tb_multicycle.sv"; ok = True
COMMIT = {"rd_we", "mem_read", "mem_write", "mem_wstrb", "commit_valid", "status", "commit_pc", "instruction", "next_pc", "rd", "rd_data", "mem_addr", "mem_wdata", "register_state", "final_memory"}
only = ("if (errors == 0) begin if (got === exp)", "if (errors == 0 && (" + " || ".join(f'field == "{c}"' for c in sorted(COMMIT)) + ")) begin if (got === exp)"); steady = ("ph == 3'd0 ? imem_word : ~imem_word", "imem_word")
orig = run.workdir
def patched(extra):
    def f(ch, t_, mu=None):
        d = orig(ch, t_, mu); p = d / tb; x = p.read_text()
        for a, b in extra: assert x.count(a) == 1, a; x = x.replace(a, b)
        p.write_text(x); return d
    return f
for name, mu, extra, want in (("memory data register captures every cycle, commits only", t.D8, [only], "PASS"), ("memory data register captures every cycle, all checks", t.D8, [], "FAIL"), ("instruction register always enabled, steady instruction memory, commits only", t.D4, [only, steady], "PASS"), ("instruction register always enabled, changing instruction input, commits only", t.D4, [only], "FAIL"), ("operand B not captured, commits only", t.D5, [only], "FAIL")):
    run.workdir = patched(extra); v = run.simulate("CH13", T, "icarus", mu)["verdict"]; ok &= v == want; print(f"{name}: {v}, predicted {want}")
print("2 defects are hidden without phase checks or without a changing input; 5 predictions correct" if ok else "unexpected result"); sys.exit(not ok)
