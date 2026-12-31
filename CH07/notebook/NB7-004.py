# %% [markdown]
# # NB7-004 Mutation Signature Search
# **Predict:** a minimal vector exists for each defect: different sign bits, any taken branch, any jump, an odd JALR sum.
# %%
import sys, itertools; sys.path.insert(0, "../model")
from control_flow_model import *
def broken(kind):
    def f(pc, a, b, i, f3, c):
        r = dict(transition(pc, a, b, i, f3, c))
        if kind == "BLT unsigned" and c == {"branch"} and f3 == 4: t = a < b; r.update(taken=t, redirect=t, next=(pc + sg(i)) % M if t else (pc + 4) % M)
        if kind == "Target base PC + 4" and r["redirect"] and c != {"jalr"}: r["next"] = (r["next"] + 4) % M
        if kind == "Link equals the target": r["link"] = r["next"]
        if kind == "JALR bit 0 kept" and c == {"jalr"} and r["redirect"]: r["next"] = (a + sg(i)) % M
        return r
    return f
S = [(pc, a, b, i, f3, c) for c, f3 in (({"branch"}, 0), ({"branch"}, 4), ({"jal"}, 0), ({"jalr"}, 0)) for pc in (0,) for a in (0, 1, M - 1) for b in (0, 1) for i in (8, 1) if not (i % 2 and c != {"jalr"})]
print("defect                  vector (class f3 rs1 rs2 offset)       first divergence            repaired")
for k in ("BLT unsigned", "Target base PC + 4", "Link equals the target", "JALR bit 0 kept"):
    v = next(v for v in S if broken(k)(*v) != transition(*v)); g, w = transition(*v), broken(k)(*v); q = next(x for x in g if g[x] != w[x]); assert broken("none")(*v) == g
    print(f"{k:23} {next(iter(v[5])):6} {v[4]:03b} {v[1]:08X} {v[2]:08X} +{v[3]}      {q}: {g[q]:08X} -> {w[q]:08X}   PASS")
# %% [markdown]
# Root causes: missing signed interpretation, wrong base address, link taken after the target selector, missing low-bit rule. The same defects are injected into the RTL in RTL7-002, RTL7-003 and RTL7-005.
