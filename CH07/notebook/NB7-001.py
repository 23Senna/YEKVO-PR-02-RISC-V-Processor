# %% [markdown]
# # NB7-001 PC Transition Explorer
# **Predict:** without a redirect the next address is PC + 4 modulo 2^32. A legal redirect selects its target.
# %%
import sys, csv; sys.path.insert(0, "../model")
from control_flow_model import *
cases = [("sequential", p, None) for p in (0, 4, 8, 0xFFFFFFF8, 0xFFFFFFFC)] + [("redirect", p, t) for p, t in ((0x100, 0xF8), (0x100, 0x200), (0xFFFFFFFC, 0x10), (0, 0xFFFFFFF0))]
rows = []
for kind, pc, target in cases:
    r = transition(pc, 0, 0, 0 if target is None else (target - pc) % M, 0, set() if target is None else {"jal"}); rows.append((kind, f"{pc:08X}", f"{r['next']:08X}", r["redirect"]))
    assert r["next"] == ((pc + 4) % M if target is None else target); print(*rows[-1], sep="  ")
blocked = transition(0x100, 0, 0, 0x40, 0, {"jal", "branch"}); print("illegal request: next", f"{blocked['next']:08X}", "redirect", blocked["redirect"]); assert blocked["next"] == 0x104 and not blocked["redirect"]
with open("../../evidence/CH07/nb7_001_transitions.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["kind", "pc", "next_pc", "redirect"]); c.writerows(rows)
print("PASS")
