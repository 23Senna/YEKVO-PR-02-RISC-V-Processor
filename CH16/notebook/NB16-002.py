# %% [markdown]
# # NB16-002 Redirect and Kill Schedule Model
# Now with five stages. Every fetched instruction gets a number (T1, T2, ...). The branch decides in EX.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs16 import *
p = make16(GOLDEN16); im, rows = p[0], p[4]; w = simulate16(im, rows); L = ledger(im, rows, w); num = {(r[1], r[2]): r[0] for r in L}; z = lambda t: "-" if t is None else f"T{num[(rows[t]['pc'], True) if t >= 0 else (address(t), False)]}"; out = []
for i, c in enumerate(w[:-1], 1):
    ev = (f"redirect by {z(c['stages'][2])}, removed {' '.join(z(t) for t in c['dead'])}" if c["redirect"] else ""); out.append((i, *map(z, c["stages"]), ev)); print(f"{i:2}", *(f"{x:3}" for x in out[-1][1:6]), ev)
with open("../../evidence/CH16/nb16_002_cycles.csv", "w", newline="") as f: q = csv.writer(f, lineterminator="\n"); q.writerow(["cycle", "IF", "ID", "EX", "MEM", "WB", "event"]); q.writerows(out)
# %% [markdown]
# Authority of each fetched instruction.
# %%
A = [(f"T{n}", text(im[a]), "accepted" if ok else "rejected", s or "-", "yes" if ok else "no") for n, a, ok, own, s in L]; print(*(" | ".join(a) for a in A), sep="\n")
with open("../../evidence/CH16/nb16_002_ledger.csv", "w", newline="") as f: q = csv.writer(f, lineterminator="\n"); q.writerow(["number", "instruction", "path", "removed_in", "commits"]); q.writerows(A)
assert [a[2] for a in A] == ["accepted", "rejected", "rejected", "accepted"] and [a[3] for a in A] == ["-", "ID", "IF", "-"]
# %% [markdown]
# The owner T1 stays valid: it is the instruction that decided, and it still has to commit (a jump must also write its link). Instructions in MEM and WB are older, so the decision cannot change them.
# Four rules, checked on many programs.
# %%
S = suites16(); n = r = d = 0
for k in ("owners", "boundary", "flow", "flow_gaps"):
    for e in S[k].values():
        w = simulate16(e[0], e[4], e[5]); n += 1
        for a, b in zip(w, w[1:]):
            own = a["stages"][3] if a["stop"] else a["stages"][2] if a["redirect"] else None
            if own is not None: r += 1; d += len(a["dead"]); assert own in b["stages"][3:] and all(t not in b["stages"] for t in a["dead"]) and all(t is None or t >= 0 for t in a["stages"][3:]) and b["stages"][1] is None and b["stages"][2] is None
        assert [c["stages"][4] for c in w if c["stages"][4] is not None] == list(range(len(e[4])))
print(f"{n} programs, {r} redirects and stops, {d} removed instructions:\n1 the owner goes on\n2 a removed instruction is gone after the clock edge\n3 MEM and WB are never removed\n4 every accepted instruction commits once and in order")
