# %% [markdown]
# # ISA16-001 to ISA16-005: RTL traces against values written by hand
# Run after `run.py CH16`. Sources: `trace_isa_rtl.csv` and `stages_isa_rtl.csv` in `evidence/CH16`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs16 import *
ev = "../../evidence/CH16/"; rd = lambda n: list(csv.DictReader(open(ev + n))); T, G = rd("trace_isa_rtl.csv"), rd("stages_isa_rtl.csv"); sel = lambda L, p: [q for q in L if q["program"] == p]; B = "next 0000000C"
# commits (result, cycle); stall cycles; redirect cycle; operand source of the branch
H = {"ISA16-001": ([(B, 5), ("x7 = 00000007", 8)], [], [3], "0"), "ISA16-002": ([("next 00000004", 5), ("x6 = 00000063", 6), ("x8 = 00000058", 7), ("x7 = 00000007", 8)], [], [], "0"),
     "ISA16-003": ([(B, 5), ("x6 = 80FF7F01", 8)], [], [3], "0"), "ISA16-004": ([("x1 = 00000004", 5), ("x7 = 00000007", 8)], [], [3], "0"),
     "ISA16-005a": ([("x5 = 00000000", 5), ("next 00000010", 6), ("x7 = 00000007", 9)], [], [4], "2"), "ISA16-005b": ([("x5 = 00000000", 5), ("next 00000010", 7), ("x7 = 00000007", 10)], [3], [5], "1")}
rows = []; n = 0
for p, (L, st, tu, src) in H.items():
    t, g = sel(T, p), sel(G, p); assert len(t) == len(L), p
    for q, e in zip(t, L):
        r = f"x{q['rd']} = {q['rd_data'].upper()}" if q["rd_we"] == "1" else f"next {q['next_pc'].upper()}"; c = next(int(x["cycle"]) for x in g if x["WB"] == q["pc"]); assert (r, c) == e, (p, r, c, e); n += 1; rows.append((p, text(int(q["instruction"], 16)), r, c))
    a, b = [int(x["cycle"]) for x in g if x["stall"] == "1"], [int(x["cycle"]) for x in g if x["redirect"] == "1"]; assert (a, b) == (st, tu), (p, a, b); assert not b or g[b[0] - 1]["fwd_a"] == src; assert all(q["mem_write"] == "0" for q in t); print(f"{p:11} commits {[c for *_, c in rows if _[0] == p]}  stall {a or '-'}  redirect {b or '-'}  ", "; ".join(r for q, _, r, _c in rows if q == p))
print(n, "commits equal to the values written by hand")
with open(ev + "isa16_commits.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["program", "instruction", "result", "commit_cycle"]); w.writerows(rows)
# %% [markdown]
# ISA16-003: memory before and after. The two stores on the wrong path are at address 80 and 85.
# %%
s = make16(ISA16["ISA16-003"])[6].words(); M_ = [(f"{a:X}", f"{MEM0[a]:08X}", f"{s[a]:08X}", f"{v:08X}") for a, v in ((0x80, R16[11]), (0x84, (MEM0[0x84] & ~0xFF00) | (R16[12] & 255) << 8))]; print(*(f"{a}: before {b}, after {c}, with the wrong store {v}" for a, b, c, v in M_), sep="\n"); assert all(b == c != v for _, b, c, v in M_)
with open(ev + "isa16_memory.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["address", "before", "after", "if_the_store_escaped"]); w.writerows(M_)
