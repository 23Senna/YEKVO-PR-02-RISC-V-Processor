# %% [markdown]
# # NB5-004 Mutation Explorer: smallest distinguishing sequence
# **Predict:** writable x0 needs one write and one read. The wrong port-2 address also needs one write, because x0 differs from the written register.
# %%
import sys, itertools; sys.path.insert(0, "../model")
from regfile_model import RegFile
class X0(RegFile):
    def read(self, a): return self.x.get(a, 0 if a == 0 else None)
    def write(self, we, a, d):
        if we: self.x[a] = d
class Port2(RegFile):
    def read_pair(self, a, b): return self.read(a), self.read(a)
def smallest(M):
    for n in range(3):
        for ws in itertools.product(((0, 1), (1, 1), (2, 2)), repeat=n):          # (register, value)
            for a, b in itertools.product(range(3), repeat=2):
                g, m = RegFile(), M(); [(g.write(1, *w), m.write(1, *w)) for w in ws]; e, x = g.read_pair(a, b), m.read_pair(a, b)
                if None not in e and e != x: return n, ws, (a, b), e, x
for n, M in (("writable x0", X0), ("port 2 uses port 1 address", Port2)): k, ws, rd, e, x = smallest(M); print(f"{n}: {k} write(s) {[f'x{r}={v}' for r, v in ws]}, read x{rd[0]},x{rd[1]}: expected {e}, broken {x}"); assert k == 1
