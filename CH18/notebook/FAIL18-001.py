# %% [markdown]
# # FAIL18-001 Wrong UART Decode
# The program stores 55 to the UART. The decoder sends the UART address to the RAM.
# Prediction: the request in cycle 5 is right. First difference at ownership: sel_ram expected 0, actual 1. No character, and RAM word 0 changes.
# %%
import csv, importlib.util, subprocess, tempfile; from pathlib import Path
R = Path("../..").resolve(); s = importlib.util.spec_from_file_location("t", R / "CH18/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); D = t.E1
def run(edit):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "vec").symlink_to(R / "evidence/CH18/vectors"); x = (R / D["file"]).read_text()
        for a, b in zip(D["old"], D["new"]) if edit else (): x = x.replace(a, b)
        (d / "decoder.sv").write_text(x); files = [str(d / "decoder.sv") if f == D["file"] else str(R / f) for f in t.SOC] + [str(R / "CH18/tb/tb_soc.sv")]
        subprocess.run(["iverilog", "-g2012", "-I", str(R / "common/tb"), "-s", "tb_soc", "-o", str(d / "s"), *files], check=True, capture_output=True); o = subprocess.run(["vvp", str(d / "s"), "+SUITE=char"], cwd=d, capture_output=True, text=True).stdout; return next(csv.DictReader(open(d / "requests_char_rtl.csv"))), [l for l in o.splitlines() if "MISMATCH" in l]
good, a = run(False); wrong, b = run(True); print("Correct:", a or "no difference"); [print(l) for l in b]
assert not a and "checker=ownership program=one_char cycle=5 field=sel_ram expected=0 actual=1" in b[0]
# %% [markdown]
# The same store at each checkpoint of table 18.4.
# %%
out = []
for step, L in (("Commit and request origin", ("pc", "cycle")), ("Data transaction", ("address", "byte_enable", "write_data")), ("Ownership", ("sel_ram", "sel_uart", "unmapped")), ("Target state", ("uart_accept", "ram_word_after"))):
    for k in L: out.append((step, k, good[k], wrong[k], "equal" if good[k] == wrong[k] else "different")); print(*out[-1], sep=" | ")
assert [o[0] for o in out if o[4] == "different"][0] == "Ownership" and all(o[4] == "equal" for o in out[:5])
with open(R / "evidence/CH18/fail18_001.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["checkpoint", "signal", "correct", "defect", "comparison"]); c.writerows(out)
# %% [markdown]
# Root cause: the decoder, not the core and not the UART. Repair: restore the two lines of the decoder, then run everything again.
# %%
for o, n in zip(D["old"], D["new"]): print("-", n); print("+", o)
L = [q for q in csv.DictReader(open(R / "evidence/CH18/defects.csv")) if q["defect"].startswith(D["name"])]; [print(f"{q['exercise']}: {q['defect']}: {q['verdict']}, repaired {q['repaired']}") for q in L]; assert len(L) >= 4 and all(q["verdict"] == "DETECTED" and q["repaired"] == "PASS" for q in L)
