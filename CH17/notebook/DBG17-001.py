# %% [markdown]
# # DBG17-001 Correct Blocks, Broken Processor
# One wire of the top level is wrong: the commit takes rd from EX/MEM instead of MEM/WB (row C36). No block is changed.
# Prediction: golden program, cycle 5, rd expected 2, actual 3. The register MEM/WB still holds the right rd.
# %%
import csv, importlib.util, subprocess, sys, tempfile; from pathlib import Path
R = Path("../..").resolve(); s = importlib.util.spec_from_file_location("t", R / "CH17/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); D = t.D1
def boundary(edit):
    """Golden program with the boundary trace; only edurv32_core.sv may be edited."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "vec").symlink_to(R / "evidence/CH17/vectors"); core = (R / t.C).read_text(); core = core.replace(D["old"], D["new"]) if edit else core; (d / "core.sv").write_text(core); files = [str(R / f) for f in t.SRC if f != t.C] + [str(d / "core.sv")] + [str(R / f) for f in t.TB]
        subprocess.run(["iverilog", "-g2012", "-I", str(R / "common/tb"), "-s", "tb_core17", "-o", str(d / "s"), *files], check=True, capture_output=True); o = subprocess.run(["vvp", str(d / "s"), "+SUITE=golden"], cwd=d, capture_output=True, text=True).stdout; return list(csv.DictReader(open(d / "boundary_golden_rtl.csv"))), next((l for l in o.splitlines() if "MISMATCH" in l), "no difference")
good, a = boundary(False); wrong, b = boundary(True); print("Correct:", a); print("Defect: ", b); assert a == "no difference" and "checker=architecture program=golden cycle=5 stage=WB field=rd expected=2 actual=3" in b
# %% [markdown]
# Which side of the connection is wrong? Compare the producer output and the consumer input in every cycle before and at the first difference.
# %%
first = next(i for i, (g, w) in enumerate(zip(good, wrong)) if g["wb_valid"] == "1" and g["commit_in_rd"] != w["commit_in_rd"]); g, w = good[first], wrong[first]; out = []
for part, f, name in (("Producer", "wb_rd", "MEM/WB rd"), ("Producer", "wb_data", "MEM/WB value"), ("Producer", "wb_pc", "MEM/WB PC"), ("Wrong source", "mem_rd", "EX/MEM rd"), ("Consumer input", "commit_in_rd", "commit rd"), ("Consumer input", "commit_in_data", "commit value"), ("Effect", "rf_waddr", "register written"), ("Effect", "rf_wdata", "value written")): out.append((part, name, g[f].lstrip("0") or "0", w[f].lstrip("0") or "0", "equal" if g[f] == w[f] else "first difference")); print(f"cycle {g['cycle']} | " + " | ".join(out[-1]))
assert [o[4] for o in out] == ["equal"] * 4 + ["first difference", "equal", "first difference", "equal"] and first == 4
with open(R / "evidence/CH17/dbg17_001.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["side", "signal", "correct", "defect", "comparison"]); c.writerows(out)
# %% [markdown]
# The producer is right, the input of the consumer is wrong. Error kind: cross-block connection, row C36, HDS-PI-026 and 027. Repair: one wire. The repaired run and the full regression are in `evidence/CH17`.
# %%
q = [d for d in csv.DictReader(open(R / "evidence/CH17/defects.csv")) if d["defect"].startswith(D["name"])]; print(*(f"{d['exercise']}: {d['defect']}: {d['verdict']}, repaired {d['repaired']}" for d in q), sep="\n"); assert q and all(d["verdict"] == "DETECTED" and d["repaired"] == "PASS" for d in q)
print(f"- {D['new']}\n+ {D['old']}")
