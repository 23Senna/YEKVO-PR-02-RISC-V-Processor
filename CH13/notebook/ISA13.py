# %% [markdown]
# # ISA13-001 to ISA13-005: phase tables from the RTL trace, against values written by hand
# Run after `run.py CH13`. Source: `evidence/CH13/path_isa_rtl.csv` and `trace_isa_rtl.csv`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs13 import *
ev = "../../evidence/CH13/"; P = list(csv.DictReader(open(ev + "path_isa_rtl.csv"))); T = list(csv.DictReader(open(ev + "trace_isa_rtl.csv")))
def cyc(p, i): return [q for q in P if q["program"] == p and int(q["index"]) == i]
def row(p, i): return next(q for q in T if q["program"] == p and int(q["cycle"]) == i)
def show(p, i, cols): print(p, text(int(row(p, i)["instruction"], 16))); [print("   ", q["phase"], *(f"{c}={q[c]}" for c in cols)) for q in cyc(p, i)]
show("ISA13-001", 0, ("pc", "a_q", "b_q", "exec_q", "rf_we", "pc_we")); assert row("ISA13-001", 0)["rd_data"] == "0000003c"
# %%
LOADS = [("ffffff80", "00000043"), ("00000080", "00000043"), ("ffff80ff", "00000042"), ("000080ff", "00000042"), ("80ff7f01", "00000040"), ("0000007f", "00000041"), (None, "00000044")]; out = []
for i, (v, ea) in enumerate(LOADS):
    c = cyc("ISA13-002", i); r = row("ISA13-002", i); assert "".join(q["phase"] for q in c) == "FDXMC" and [q["mem_read"] for q in c] == list("00010") and [q["rf_we"] for q in c][:4] == list("0000") and c[3]["exec_q"] == ea and (r["rd_data"] == v and r["rd_we"] == "1" if v else r["rd_we"] == "0")
    out.append((text(int(r["instruction"], 16)), ea.upper(), c[4]["mdr_q"].upper(), (v or "x0 stays 0").upper().replace("X0 STAYS", "x0 stays"))); print(*out[-1], sep="  ")
# %%
STORES = [("0010", "0000d400"), ("1000", "d4000000"), ("1100", "c3d40000"), ("1111", "a1b2c3d4"), ("0000", "00000000")]
for i, (b, d) in enumerate(STORES):
    c = cyc("ISA13-003", i); r = row("ISA13-003", i); assert (r["mem_wstrb"], r["mem_wdata"]) == (b, d) and [q["mem_write"] for q in c] == (list("00001") if i < 4 else list("00000")); print(text(int(r["instruction"], 16)), r["status"], r["mem_addr"], b, d, "write only in COMMIT" if i < 4 else "no write")
# %%
for i, (pc, ex, nxt, st) in enumerate([("00000000", "00000008", "00000008", "supported"), ("00000008", "0000000c", "0000000c", "supported"), ("0000000c", "00000012", "0000000c", "target_misaligned")]):
    c = cyc("ISA13-004", i); r = row("ISA13-004", i); assert {q["pc"] for q in c} == {pc} and c[3]["exec_q"] == ex and (r["next_pc"], r["status"]) == (nxt, st); print(text(int(r["instruction"], 16)), "PC", pc, "exec_q after EXECUTE", ex, "cond_q", c[3]["cond_q"], "next PC", nxt, st)
for p, st in (("ISA13-005a", "deferred"), ("ISA13-005b", "illegal")):
    for i in (0, 1): c = cyc(p, i); r = row(p, i); assert "".join(q["phase"] for q in c) == "FDC" and r["status"] == st and r["next_pc"] == "00000000" and all(q[k] == "0" for q in c for k in ("rf_we", "mem_read", "mem_write", "pc_we"))
    print(r["instruction"], st, "FDC, twice, PC stays 0, no effect")
