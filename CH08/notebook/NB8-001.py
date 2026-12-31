# %% [markdown]
# # NB8-001 Route Table Explorer
# **Predict:** every legal code selects one source. The selector codes are project choices; the ISA only says which values the instruction uses.
# %%
import sys, csv; sys.path.insert(0, "../model")
from datapath_oracle import *
V = dict(rs1=0x11111111, rs2=0x22222222, pc=0x100, imm=0xC); ALU = 0x33333333; rows = []
for a in range(4):
    for b in range(2):
        for w in range(4):
            r = route(**V, op=0, a_sel=a, b_sel=b, wb_sel=w); wb = {0: ALU, 1: V["pc"] + 4, 2: V["imm"]}.get(w, 0)
            rows.append((a, b, w, A_SOURCE.get(a, "invalid"), B_SOURCE[b], WB_SOURCE.get(w, "invalid"), f"{r['a']:08X}", f"{r['b']:08X}", f"{wb:08X}", "illegal" if r["illegal"] else "legal", ", ".join(k for k, c in ROUTE.items() if (c["a"], c["b"], c["wb"]) == (a, b, w) and c["we"])))
with open("../../evidence/CH08/nb8_001_route_table.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["a_sel", "b_sel", "wb_sel", "alu_a", "alu_b", "write_back", "a_value", "b_value", "wb_value", "status", "used_by"]); c.writerows(rows)
for q in rows:
    if q[-1] or q[9] == "illegal" and q[1] == 0: print(*q, sep=" | ")
# %%
for m in (A_SOURCE, B_SOURCE, WB_SOURCE): assert len(set(m.values())) == len(m)      # one code, one source
assert set(A_SOURCE) < set(range(4)) and set(B_SOURCE) == {0, 1} and set(WB_SOURCE) < set(range(4)) and all((q[9] == "illegal") == ("invalid" in q[3:6]) for q in rows)
print(len(rows), "combinations,", sum(q[9] == "legal" for q in rows), "legal. ALU-B has one selector bit, so it has no invalid code. PASS")
