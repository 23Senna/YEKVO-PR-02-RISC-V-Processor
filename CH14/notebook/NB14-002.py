# %% [markdown]
# # NB14-002 Architectural Trace versus Cycle Trace
# Ten instructions (ISA14-001). Left: the sequential step model of Chapter 11, which knows no cycles. Right: the schedule model, which knows no values. They meet only at the commit number.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs14 import *
p = inside()["isa"]["ISA14-001"]; rows, occ = p[4], occupancy(fetch_list(p[5])); C = {t: c + 1 for c, t in commit_cycles(occ)}; assert len(rows) == 10 and len(occ) == 14
print("Architectural trace"); [print(f"  {i}  PC {q['pc']:02X}  {text(q['instruction']):22} x{q['rd']} = {q['rd_data']:08X}") for i, q in enumerate(rows)]
print("Cycle trace"); [print("  " + "".join(f"{x:>5}" for x in r)) for r in [["cycle", *STAGES], *table(occ)]]
# %%
with open("../../evidence/CH14/nb14_002_traces.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["commit", "instruction", "result", "fetch_cycle", "commit_cycle"]); w.writerows((i, text(q["instruction"]), f"x{q['rd']} = {q['rd_data']:08X}", p[5][i] + 1, C[i]) for i, q in enumerate(rows))
T = list(csv.DictReader(open("../../evidence/CH14/trace_isa_rtl.csv"))); R = [q for q in T if q["program"] == "ISA14-001"]; G = [q for q in csv.DictReader(open("../../evidence/CH14/stages_isa_rtl.csv")) if q["program"] == "ISA14-001"]
assert [(int(q["pc"], 16), int(q["rd"]), int(q["rd_data"], 16)) for q in R] == [(q["pc"], q["rd"], q["rd_data"]) for q in rows]; print("RTL commits equal to the architectural trace: 10")
assert [int(q["cycle"]) for q in G if q["WB"] != "-"] == [C[i] for i in range(10)]; print("RTL commit cycles equal to the cycle trace: 10")
# %%
c = 7; r = occ[c - 1]; s = State(0, R0, MEM0); [step(s, q["instruction"]) for q in rows[:r[4]]]
print(f"Cycle {c}: five instructions are in the pipeline: " + ", ".join(f"{a} I{t}" for a, t in zip(STAGES, r))); print(f"Before the end of this cycle only I0 to I{r[4] - 1} have changed registers: x1 = {s.x[1]:08X}, x2 = {s.x[2]:08X}, x3 = {s.x[3]:08X} (old)"); assert s.x[3] == R0[3]
# %% [markdown]
# The architectural trace has 10 rows, the cycle trace 14. In Chapter 15 the cycle trace will change because of stalls. The architectural trace will not.
