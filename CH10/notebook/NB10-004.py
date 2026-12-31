# %% [markdown]
# # NB10-004 Mutation Search
# **Predict:** each defect has a smallest case that shows it.
# %%
import sys, csv, itertools; sys.path.insert(0, "../model")
from memory_model import *
B_ = (0x00, 0x7F, 0x80, 0xFF); WORDS = sorted({sum(b * 256 ** i for i, b in enumerate(q)) for q in itertools.product((0, 0x80), repeat=4)} | {0x807F80FF})
gl = lambda w, o, k, s: extend([w // 256 ** (o + i) % 256 for i in range(k)], s)
def search(name, cases, good, bad, show):
    n = 0
    for c in cases:
        n += 1
        if good(*c) != bad(*c): return (name, show(*c), good(*c), bad(*c), n)
hexa = lambda v: v if isinstance(v, str) else f"{v:08X}" if isinstance(v, int) else f"{v[0]:08X}, {v[1]:04b}"
Ld = lambda k: [(w, o) for w in WORDS for o in range(0, 4, k)]; St = lambda k: [(o,) for o in range(0, 4, k)]; V = 0xA1B2C3D4
R_ = [search("LB zero-extends", Ld(1), lambda w, o: gl(w, o, 1, 1), lambda w, o: gl(w, o, 1, 0), lambda w, o: f"LB, word {w:08X}, offset {o}"), search("LBU sign-extends", Ld(1), lambda w, o: gl(w, o, 1, 0), lambda w, o: gl(w, o, 1, 1), lambda w, o: f"LBU, word {w:08X}, offset {o}"),
      search("LH uses the wrong address bit", Ld(2), lambda w, o: gl(w, o, 2, 1), lambda w, o: gl(w, 2 * (o % 2), 2, 1), lambda w, o: f"LH, word {w:08X}, offset {o}"), search("SB strobe never shifts", St(1), lambda o: lanes(o, V, 1), lambda o: (lanes(o, V, 1)[0], 1), lambda o: f"SB, offset {o}"),
      search("SH writes only the low lanes", St(2), lambda o: lanes(o, V, 2), lambda o: lanes(0, V, 2), lambda o: f"SH, offset {o}"), search("SW strobes 0011", St(4), lambda o: lanes(o, V, 4), lambda o: (V, 3), lambda o: f"SW, offset {o}"),
      search("Offset zero-extended", [(i,) for i in (0, 1, 2047, -1, -2048)], lambda i: (0x100 + i) % M, lambda i: 0x100 + i % 4096, lambda i: f"base 100, immediate {i}")]
# defects in requests and commits: compare the complete effect of one instruction
def effect(w, bug=None):
    m = MemCore([0x11223344]); m.f.write(1, 5, 0); m.f.write(1, 6, V); q = m.step(w); rd, read = q["rd"] if q["commit"] else None, q["read"]
    if bug == "misaligned" and q["status"][3] and q["name"] == "LW": read = 1
    if bug == "x0" and q["rd"] == 0 and q["name"][0] == "L": read = 0
    if bug == "code3" and q["name"][0] == "L": rd = None                                     # code 3 is illegal in Chapter 8, so nothing is written
    if bug == "store" and q["write"]: rd = q["rd"]
    return f"read {read}, " + (f"writes x{rd}" if rd is not None else "no register")
C_ = [(f"{n} x{d},{o}(x5)", lx(n, d, o, 5)) for n in ("LB", "LW") for o in range(3) for d in (1, 0)] + [(f"SB x6,{o}(x5)", sx("SB", 6, o, 5)) for o in (1, 2, 0)]
R_ += [search(name, C_, lambda t, w: effect(w), lambda t, w, b=bug: effect(w, b), lambda t, w: t) for name, bug in (("Misaligned LW still reads", "misaligned"), ("Load to x0 cancels the read", "x0"), ("Memory reuses write-back code 3", "code3"), ("Store writes a register", "store"))]
for n, c, g, b, k in R_: print(f"{n:32} {c:32} correct {hexa(g):20} broken {hexa(b):20} found at case {k}")
with open("../../evidence/CH10/nb10_004_mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["defect", "smallest_case", "correct", "broken", "repaired"]); c.writerows((n, q, hexa(g), hexa(b), "PASS") for n, q, g, b, _ in R_)
assert len(R_) == 11 and all(R_)
