# %% [markdown]
# # NB15-003 Youngest-Producer Priority Search
# The right rule: take the youngest older writer. The wrong rule: take the oldest one. Search for the shortest program that shows the difference.
# %%
import sys, csv, itertools; sys.path.insert(0, "../model")
from programs15 import *
def oldest(rs, older, rows):
    w = [(age, st) for age, st in older if age is not None and rows[age]["rd_we"] and rows[age]["rd"] == rs]
    if rs is None or not w: return RF, None
    age, st = min(w); return ({"EX": EX_MEM, "MEM": MEM_WB, "WB": WB_ID}[st], age) if not (st == "EX" and is_load(rows[age])) else (STALL, age)
I = ["addi x5,x0,1", "addi x5,x0,2", "add x6,x5,x0", "addi x15,x20,1"]; found = {}
for n in (2, 3):
    for L in itertools.product(I, repeat=n):
        p = make(list(L)); a, b = simulate(*p[4:6]), simulate(*p[4:6], oldest); va = [c["ex"] for c in a]; vb = [c["ex"] for c in b]
        if va != vb: found.setdefault(n, []).append((L, next(i for i in range(len(va)) if va[i] != vb[i]), va, vb))
print("2 instructions:", len(found.get(2, [])), "programs differ; 3 instructions:", len(found[3])); assert 2 not in found
L, c, va, vb = next(x for x in found[3] if x[0] == tuple(I[:3])); print("shortest:", "; ".join(L)); print(f"cycle {c + 1}: right rule {va[c][0]}, wrong rule {vb[c][0]}"); assert (c + 1, va[c][0][0], vb[c][0][0]) == (5, EX_MEM, MEM_WB)
# %% [markdown]
# At least three instructions are needed: two writers of the same register and one reader. A test with only one writer cannot find this defect.
# The RTL with this defect (HDS15-001) gives the same first difference.
# %%
d = next(q for q in csv.DictReader(open("../../evidence/CH15/defects.csv")) if q["exercise"] == "HDS15-001" and q["defect"] == "MEM/WB has priority over EX/MEM"); print(d["first_divergence"]); assert "program=priority cycle=5 stage=EX field=fwd_a expected=2 actual=1" in d["first_divergence"] and d["repaired"] == "PASS"
n = k = 0
for s in range(300): p = make(*dependent_program(s)[:3]); w = simulate(*p[4:6]); v = simulate(*p[4:6], oldest); n += 1; k += [c["ex"] for c in w] != [c["ex"] for c in v]
print(f"{k} of {n} random programs also show the difference")
