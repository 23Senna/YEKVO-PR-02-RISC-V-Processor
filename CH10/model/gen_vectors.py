import csv
from collections import Counter
from pathlib import Path
from memory_model import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH10"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); i32 = lambda: r.getrandbits(32); W = lambda n, t: (out / n).write_text("".join(t))
W("decode_all.txt", ["%02x %d %d%d %d %d %d%d\n" % (o, f, *(mem_decode(o, f)[k] for k in ("load", "store", "size", "unsigned", "supported", "illegal"))) for o in range(128) for f in range(8)])
WORDS = [0x807F80FF, 0x7F807F00, 0x89ABCDEF, 0xA1B2C3D4, 0, 0xFFFFFFFF, 0x80008000, 0x7FFF7FFF]; T = [(n, o, u) for n in (1, 2, 4) for o in range(0, 4, n) for u in (0, 1) if not (n == 4 and u)]
ld = [(w, n, o, u) for w in WORDS + [i32() for _ in range(400)] for n, o, u in T]; W("load.txt", ["%08x %d %d %d %08x\n" % (w, o, CODE[n], u, extend([w // 256 ** (o + i) % 256 for i in range(n)], not u)) for w, n, o, u in ld])
def after(w, o, v, n): m = ByteMemory([w]); m.write(o, v, n); return m.word(0)
st = [(v, w, n, o) for v, w in [(0xA1B2C3D4, 0), (0xA1B2C3D4, 0xFFFFFFFF), (0x11223344, 0xA1B2C3D4)] + [(i32(), i32()) for _ in range(400)] for n in (1, 2, 4) for o in range(0, 4, n)]
W("store.txt", ["%08x %d %d %08x %x %08x %08x\n" % (v, o, CODE[n], *lanes(o, v, n), w, after(w, o, v, n)) for v, w, n, o in st])
pa = [(k, s, n, a) for k in (0, 1, 2) for s in (0, 1) for n in (1, 2, 4) for a in [0, 1, 2, 3, 0xFFFFFFFC, 0xFFFFFFFD, 0xFFFFFFFE, 0xFFFFFFFF] + [i32() for _ in range(60)]]
W("path.txt", ["%d%d %d %d %08x %08x %d%d %d\n" % (k == 1, k == 2, s, CODE[n], a, a - a % 4, k == 1 and s and a % n == 0, k == 2 and s and a % n == 0, k > 0 and s and a % n > 0) for k, s, n, a in pa])
FMT = "%d %08x %08x %d%d%d%d %d%d %08x %08x %x %08x %08x %08x %d%d %08x %08x %08x %08x %08x %d %d %08x %08x %s\n"; H = Counter()
def line(w, q, run=1, note="-"):
    s = "supported deferred illegal misaligned".split()[q["status"].index(1)]; H[(q["name"] or q["cls"], s)] += run
    if q["name"] and q["status"][0]: H[("offset", q["name"], q["alu"] % 4)] += run
    return FMT % (run, w, q["pc"], *q["status"], q["read"], q["write"], q["addr"], q["wdata"], q["wstrb"], q["rdata"], q["load"], q["wb"], q["loadc"], q["commit"], q["d1"], q["d2"], q["imm"], q["alu"], q["next"], q["name"] is None, q["misaligned"], q["pc_after"], q["after"] or 0, note.replace(" ", "_").replace(",", ";")) if q["name"] else \
           FMT % (run, w, q["pc"], *q["status"], 0, 0, 0, 0, 0, 0, 0, q["wb"], 0, q["commit"], q["d1"], q["d2"], q["imm"], q["alu"], q["next"], 1, q["misaligned"], q["pc_after"], q["after"] or 0, note.replace(" ", "_").replace(",", ";"))
def finish(name, m, L, words): W(name + ".txt", L); W(name + "_mem.hex", ["%08x\n" % (words[i] if i < len(words) else 0) for i in range(1024)]); W(name + "_final.hex", ["%08x\n" % m.m.word(4 * i) for i in range(1024)])
def setreg(i, v): hi = ((v + 0x800) >> 12) & 0xFFFFF; return [enc_u(hi, i), enc_i(v & 0xFFF, i, 0, i)]
# directed matrix: every load and store at every offset, positive and negative immediate, x0, upper address bits, bad funct3
words = [i32() for _ in range(1024)]; words[64:66] = [0x807F80FF, 0xA1B2C3D4]; m = MemCore(words); L_ = []; base = {28: 0x100, 29: 0x203, 30: 0xFFFFFFF8, 31: 0x0001_0104}
for i in range(1, 32): [L_.append(line(w, m.step(w))) for w in setreg(i, base.get(i, i32()))]
D = [(f"{n} {o}(x28)", lx(n, 10, o, 28)) for n in ("LB", "LBU", "LH", "LHU", "LW") for o in range(4)] + [(f"{n} {o}(x28)", sx(n, 6, o + 16, 28)) for n in ("SB", "SH", "SW") for o in range(4)] + [("LB negative immediate", lx("LB", 11, -3, 29)), ("SB negative immediate", sx("SB", 7, -4, 29)), ("LW wraps past 0", lx("LW", 12, 8, 30)), ("LW to x0", lx("LW", 0, 0, 28)), ("LW rd = rs1", lx("LW", 29, -3, 29)), ("LW upper address bits", lx("LW", 13, 0, 31))]
D += [(f"LOAD funct3 {f}", enc_i(0, 28, f, 10, L)) for f in (3, 6, 7)] + [(f"STORE funct3 {f}", enc_s(0, 6, 28, f)) for f in range(3, 8)] + [("FENCE", 0x0FF0000F), ("ECALL", 0x73)]
[L_.append(line(w, m.step(w), 1, t)) for t, w in D]; finish("matrix", m, L_, words); nd = len(D)
# seeded random stream: 70% memory, 25% other supported instructions, 5% deferred or illegal
words = [i32() for _ in range(1024)]; m = MemCore(words); L_ = []; n0 = 0
for i in range(1, 32): [L_.append(line(w, m.step(w))) for w in setreg(i, i32())]
x = lambda: r.randrange(32)
for k in range(5000):
    if k % 50 == 0: [L_.append(line(w, m.step(w))) for i in BASES for w in setreg(i, r.randrange(1024) * 4 + (r.randrange(4) if r.random() < .3 else 0) + 4096 * r.getrandbits(20))]
    p = r.random(); d = r.randrange(28)
    if p < .7: w = random_access(r)
    elif p < .82: v = r.choice(list(R_OPS.values())); w = enc_r(v[0], v[1], d, x(), x())
    elif p < .88: w = enc_i(r.randrange(-2048, 2048), x(), r.choice((0, 2, 3, 4, 6, 7)), d)
    elif p < .91: w = enc_b(r.randrange(-1024, 1024) * 4, x(), x(), r.choice(list(RELATION)))
    elif p < .95: w = enc_j(r.randrange(-2**18, 2**18) * 4, d)
    else: w = r.choice([0x0FF0000F, 0x73, enc_i(0, x(), r.choice((3, 6, 7)), d, L), enc_s(0, x(), x(), r.randrange(3, 8)), enc_r(0, 1, d, x(), x())])
    run = 0 if r.random() < .03 else 1; n0 += 1 - run; L_.append(line(w, m.step(w, run), run))
finish("random", m, L_, words); nr = len(L_)
# Chapter 9 random program again, and the mini-project
_, _, S9 = random_program(3000); m = MemCore(); L_ = []
for w, p in S9: q = m.step(w); assert all(q[k] == p[k] for k in ("pc_after", "wb", "commit", "next")); L_.append(line(w, q))
finish("chapter9", m, L_, [])
m, O = run_mini(1); finish("mini", m, [line(w, q, 1, t) for t, w, q in O], INITIAL); W("mini.hex", ["%08x\n" % w for _, w in MINI] + ["00000000\n"] * (32 - len(MINI)))
cov = [(n, H[(n, "supported")], H[(n, "misaligned")], ", ".join(str(o) for o in range(4) if H[("offset", n, o)])) for n in ("LB", "LBU", "LH", "LHU", "LW", "SB", "SH", "SW")]
with open(ev / "memory_coverage.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["instruction", "accepted", "misaligned", "accepted_offsets"]); c.writerows(cov)
print(f"seed {SEED}: 1024 decode inputs, {len(ld)} load, {len(st)} store and {len(pa)} request cases; {nd} directed and {nr} random-stream instructions ({n0} with run = 0), {len(S9)} Chapter 9 instructions, {len(O)} mini-project steps")
print("illegal loads and stores:", H[("LOAD", "illegal")] + H[("STORE", "illegal")], "| deferred FENCE and SYSTEM:", H[("MISC_MEM", "deferred")] + H[("SYSTEM", "deferred")])
