# %% [markdown]
# # ISA15-001 to ISA15-005: RTL traces against values written by hand
# Run after `run.py CH15`. Sources: `trace_isa_rtl.csv`, `stages_isa_rtl.csv`, `trace_outside_rtl.csv`, `stages_outside_rtl.csv` in `evidence/CH15`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs15 import *
ev = "../../evidence/CH15/"; rd = lambda n: list(csv.DictReader(open(ev + n))); T, G = rd("trace_isa_rtl.csv"), rd("stages_isa_rtl.csv"); sel = lambda L, p: [q for q in L if q["program"] == p]
E_ = "EX/MEM"; M_ = "MEM/WB"; W_ = "WB to ID"; F_ = "-"
H = {"ISA15-001": [("x5 = 00000011", F_, F_, 5), ("x6 = 0000000E", E_, F_, 6), ("x7 = 0000001F", E_, M_, 7), ("x8 = 0000002D", E_, M_, 8)],
     "ISA15-002": [("x5 = 00000001", F_, F_, 5), ("x5 = 00000003", E_, F_, 6), ("x6 = 00000006", E_, E_, 7), ("x7 = 00000009", M_, E_, 8)],
     "ISA15-003": [("x5 = 80FF7F01", F_, F_, 5), ("x6 = 80FF7F02", M_, F_, 7), ("x7 = 01FEFE03", W_, E_, 8)],
     "ISA15-004": [("x5 = 00000011", F_, F_, 5), ("80 1111 00000011", F_, E_, 6), ("x9 = 00000084", F_, F_, 7), ("84 0011 00000011", E_, W_, 8), ("84 0100 00110000", M_, F_, 9), ("x7 = 9A110011", W_, F_, 10), ("x6 = 00000011", F_, F_, 11)],
     "ISA15-005": [("x5 = 00000000", F_, F_, 5), ("next 00000008", E_, F_, 6), ("next 00000010", M_, F_, 7), ("x7 = 00000007", F_, F_, 12)]}
n = 0; rows = []
for p, L in H.items():
    t, g = sel(T, p), sel(G, p); assert len(t) == len(L); w = simulate(*inside()["isa"][p][4:6]) if p == "ISA15-001" else None
    for q, (res, a, b, c) in zip(t, L):
        i = next(k for k, x in enumerate(g) if x["EX"] == q["pc"]); idr = [x for x in g[:i] if x["ID"] == q["pc"]][-1]; s = [{"2": E_, "1": M_}.get(g[i][k], W_ if idr[o] == "1" else F_) for k, o in (("fwd_a", "wb_rs1"), ("fwd_b", "wb_rs2"))]; cyc = next(int(x["cycle"]) for x in g if x["WB"] == q["pc"])
        r = f"x{q['rd']} = {q['rd_data'].upper()}" if q["rd_we"] == "1" else f"{int(q['mem_addr'], 16):X} {q['mem_wstrb']} {q['mem_wdata'].upper()}" if q["mem_write"] == "1" else f"next {q['next_pc'].upper()}"
        assert (r, *s, cyc) == (res, a, b, c), (p, r, s, cyc); n += 1; rows.append((p, text(int(q["instruction"], 16)), *s, r, cyc)); print(p, f"{rows[-1][1]:16}", f"rs1 {s[0]:9} rs2 {s[1]:9}", f"{r:18} cycle {cyc}")
print(n, "instructions equal to the values written by hand"); assert sum(int(x["stall"]) for x in G) == 1
with open(ev + "isa15_sources.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["program", "instruction", "rs1_from", "rs2_from", "result", "commit_cycle"]); w.writerows(rows)
# %% [markdown]
# Outside the profile: a taken branch without empty slots. The operand x5 is correct (forwarded), but younger instructions of the wrong path still commit. Chapter 16 solves this.
# %%
TO, GO = rd("trace_outside_rtl.csv"), rd("stages_outside_rtl.csv"); t = sel(TO, "taken_branch"); print([text(int(q["instruction"], 16)) for q in t[:6]]); w = [int(q["rd"]) for q in t if q["rd_we"] == "1"]; s, _ = run(assemble(OUTSIDE["taken_branch"][0]), 3, State(0, R1, MEM0)); g = next(x for x in sel(GO, "taken_branch") if x["EX"] == "00000004"); print("select for x5 in EX:", g["fwd_a"], " next PC of the branch:", t[1]["next_pc"])
assert g["fwd_a"] == "2" and t[1]["next_pc"] == "00000014" and set(w) >= {6, 7, 8} and s.x[6] == R1.get(6, 0)
q = sel(TO, "after_ecall"); assert [x["status"] for x in q[:2]] == ["deferred", "supported"]
with open(ev + "outside_profile.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["program", "correct", "this_core", "solved_in"]); c.writerows([("taken_branch", "x6, x7, x8 keep their values", "x6 = 1, x7 = 2, x8 = 3", "Chapter 16"), ("after_ecall", "stop at the ecall", "the next instruction also commits", "Chapter 16")])
