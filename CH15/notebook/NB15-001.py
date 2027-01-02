# %% [markdown]
# # NB15-001 Producer/Consumer Dependency Explorer
# Only the program order is used here: no pipeline, no cycles. A register field counts only when the instruction really reads it.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs15 import *
def show(name, src, old=()):
    p = make(src); R_ = p[4]; D = dependencies(R_); print(name)
    for i, q in enumerate(R_):
        d = [f"{o}: {text(R_[w]['instruction'])} (distance {k})" for a, o, r, w, k in D if a == i]; print(f"  {i}  {text(q['instruction']):18} {' and '.join(d) or '-'}")
    return [(name, text(R_[a]["instruction"]), o, f"x{r}", text(R_[w]["instruction"]), k) for a, o, r, w, k in D]
out = show("RAW on both operands", "add x5,x2,x3\nsub x6,x5,x4\nxor x7,x6,x5"); out += show("Two writers: the younger one counts", PRIORITY); out += show("x0 is no producer", "addi x0,x20,5\nadd x6,x0,x5"); out += show("Equal bits in an unused field", "lw x4,0(x10)\naddi x6,x2,4\nlui x7,0x20"); out += show("Store: address and data are two sources", "addi x9,x10,4\nadd x5,x2,x3\nsw x5,0(x9)")
with open("../../evidence/CH15/nb15_001_dependencies.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["case", "reader", "operand", "register", "producer", "distance"]); w.writerows(out)
assert len(out) == 6
# %% [markdown]
# WAR and WAW need no extra hardware here: registers are written in program order in WB, and every instruction reads before a younger one writes.
# Check by hand: in `addi x6,x2,4` bits 24 to 20 are 4, the same number as `rd` of the load. This is the immediate, not rs2.
# %%
w = assemble("addi x6,x2,4")[0]; print(f"{w:08X}", "bits 24:20 =", w >> 20 & 31, " reads", reads(dict(decoded=decode(w)))); assert w >> 20 & 31 == 4 and reads(dict(decoded=decode(w))) == (2, None)
