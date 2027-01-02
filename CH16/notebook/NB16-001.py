# %% [markdown]
# # NB16-001 Accepted-Path Authority Explorer
# No pipeline here. The program runs one instruction after another. Every word of the program is marked as accepted (executed) or rejected (jumped over).
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs16 import *
def effect(q):
    if q["mem_write"]: return f"store {q['mem_wdata']:08X} at {q['mem_addr']:X}"
    w = [f"x{q['rd']} = {q['rd_data']:X}"] if q["rd_we"] else []; return ", ".join(w + ([f"PC = {q['next_pc']:X}"] if moves_pc(q) else [])) or "none"
def table(name, src):
    im, g, m, pc, rows, _, s = make16(src); path = [q["pc"] for q in rows]; out = []
    for a, w in im.items():
        q = next((q for q in rows if q["pc"] == a), None); out.append((name, f"{a:02X}", text(w), "accepted" if q else "rejected", effect(q) if q else "none"))
    return path, out, s
T = []
for n in ("ISA16-001", "ISA16-002", "ISA16-003", "ISA16-004"):
    p, o, s = table(n, ISA16[n]); T += o; print(n, "PC trace:", *(f"{x:X}" for x in p)); print(*(f"   {a}  {t:18} {k:9} {e}" for _, a, t, k, e in o), sep="\n")
with open("../../evidence/CH16/nb16_001_authority.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["program", "pc", "instruction", "path", "effect"]); w.writerows(T)
# %% [markdown]
# What a rejected instruction would have done if it were executed. This is the table of forbidden effects.
# %%
R = []
for n in ("ISA16-001", "ISA16-003", "ISA16-004"):
    im, g, m, pc, rows, _, s = make16(ISA16[n]); done = {q["pc"] for q in rows}
    for a, w in im.items():
        if a not in done: q = run({a: w}, 1, State(a, R16, MEM0), 0, a + 4)[1][0]; R.append((n, f"{a:02X}", text(w), effect(q))); print(n, *R[-1][1:], sep=" | ")
with open("../../evidence/CH16/nb16_001_rejected.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["program", "pc", "instruction", "forbidden_effect"]); w.writerows(R)
# %% [markdown]
# Check against values written by hand: PC trace and final registers.
# %%
H = {"ISA16-001": ([0, 0xC], {6: 0x666, 7: 7, 8: 0x888}), "ISA16-002": ([0, 4, 8, 0xC], {6: 99, 7: 7, 8: 88}), "ISA16-003": ([0, 0xC], {6: 0x80FF7F01}), "ISA16-004": ([0, 0xC], {1: 4, 6: 0x666, 7: 7, 8: 0x888})}
for n, (p, x) in H.items(): a, _, s = table(n, ISA16[n]); assert a == p and all(s.x[i] == v for i, v in x.items()), n
s = make16(ISA16["ISA16-003"])[6].words(); assert (s[0x80], s[0x84]) == (0x80FF7F01, 0x9ABC80DE); print("4 programs equal to the values written by hand")
