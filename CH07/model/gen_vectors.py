import csv, itertools, random
from pathlib import Path
from control_flow_model import *
root = Path(__file__).resolve().parents[2]; out = root / "evidence/CH07/vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); cov = []
i32 = lambda: r.getrandbits(32)
# PC state
L = []; pc = 0
for k in range(300): rst = 0 if k in (40, 41, 150) else 1; n = [pc + 4, i32() & ~3, 0, 0xFFFFFFFC, 0x55555554][0 if k < 12 else r.randrange(5)] % M; pc = n if rst else 0; L.append("%d %08x %08x\n" % (rst, n, pc))
(out / "pc.txt").write_text("".join(L))
# comparator: boundary matrix for every funct3, then random pairs
E = [0, 1, 2, 0x7FFFFFFE, 0x7FFFFFFF, 0x80000000, 0x80000001, 0xFFFFFFFF]
B = [(a, b, f, *branch(a, b, f)) for f in range(8) for a in E for b in E]
for _ in range(2000): a = i32(); B.append((a, b := r.choice([a, i32(), a ^ (1 << 31), (a + 1) % M]), f := r.randrange(8), *branch(a, b, f)))
(out / "branch.txt").write_text("".join("%08x %08x %s %d %d\n" % (a, b, format(f, "03b"), t, i) for a, b, f, t, i in B))
for f, (n, _) in RELATION.items(): cov.append((f"{n}: taken / not taken", f"{sum(x[2] == f and x[3] for x in B)} / {sum(x[2] == f and not x[3] for x in B)}"))
cov.append(("Vectors where BLT and BLTU disagree", sum(x[2] == 4 and x[3] != branch(x[0], x[1], 6)[0] for x in B)))
# next-address decision
C = ("branch", "jal", "jalr"); F = []
def add(pc, a, b, imm, f3, *c): F.append((pc % M, a % M, b % M, imm % M, f3, frozenset(c), transition(pc % M, a % M, b % M, imm % M, f3, set(c))))
for pc in (0, 4, 0x100, 0xFFFFFFFC): add(pc, 5, 5, 64, 0)
add(0x100, 7, 7, -8, 0, "branch"); add(0x100, 7, 8, -8, 0, "branch"); add(0x200, 0, 0, 0x20, 0, "jal"); add(0x300, 0x1001, 0, 4, 0, "jalr"); add(0x300, 0x1003, 0, 0, 0, "jalr"); add(0x4C, 0, 0, 6, 0, "jal")
for f3 in range(8):
    for a, b in ((1, 1), (1, 2), (M - 1, 1), (1, M - 1)):
        for off in (16, -16, 4094, -4096): add(0x1000, a, b, off, f3, "branch")
    add(0x40, 0x1000, 0, 8, f3, "jalr")
for c in itertools.chain(itertools.combinations(C, 2), [C]):
    for f3 in range(8): add(0x80, 9, 9, 32, f3, *c)
lim = dict(branch=(-4096, 4094, 2), jal=(-2**20, 2**20 - 2, 2), jalr=(-2048, 2047, 1))
for _ in range(4000):
    c = r.choice(C + (None,)); a = i32(); b = r.choice([a, i32()]); lo, hi, st = lim[c] if c else (-2048, 2047, 1); f3 = r.choice(list(RELATION)) if c == "branch" else 0 if c == "jalr" else r.randrange(8)
    add(i32() & ~3, a, b, r.randrange(lo, hi + 1, st), f3, *([c] if c else []))
(out / "flow.txt").write_text("".join("%08x %08x %08x %08x %s %d %d %d %08x %08x %d %d %d %d\n" % (p, a, b, i, format(f, "03b"), *(k in c for k in C), t["next"], t["link"], t["taken"], t["redirect"], t["misaligned"], t["illegal"]) for p, a, b, i, f, c, t in F))
one = lambda k: [x for x in F if x[5] == {k}]
cov += [("Sequential transition", sum(not x[5] for x in F)), ("PC wrap from 0xFFFFFFFC to 0", sum(not x[5] and x[0] == M - 4 for x in F))]
cov += [(f"{n}: positive / negative offset", f"{sum(0 < x[3] < M // 2 for x in one(k))} / {sum(x[3] >= M // 2 for x in one(k))}") for k, n in (("branch", "Branch"), ("jal", "JAL"))]
cov += [("JALR: raw target with bit 0 = 1", sum((x[1] + x[3]) % 2 for x in one("jalr") if not x[6]["illegal"])), ("JALR with offset 0", sum(x[3] == 0 for x in one("jalr"))),
        ("Redirect target aligned / misaligned", f"{sum(x[6]['redirect'] and not x[6]['misaligned'] for x in F)} / {sum(x[6]['misaligned'] for x in F)}"), ("Branch with illegal funct3", sum(x[6]["illegal"] for x in one("branch"))),
        ("JALR with illegal funct3", sum(x[6]["illegal"] for x in one("jalr"))), ("More than one class", sum(len(x[5]) > 1 for x in F))]
# integration slice: every opcode once, all relations on boundary registers, then a random walk with new register values
reg = [0] * 32; pc = 0; L = []; x0 = 0
def pre(i, d): reg[i] = d if i else 0; L.append("1 %d %08x 00000000 000 0 0 0 0 0 0 0000 %08x\n" % (i, d, pc))
def use(w):
    global pc, x0
    t = execute(pc, w, reg); x0 += t["cls"] == "jal" and t["rd"] == 0
    L.append("0 0 0 %08x %s %08x %08x %08x %08x %08x %08x %d%d%d%d %08x\n" % (w, "".join(str(int(t["cls"] == k)) for k in C), pc, t["imm"], t["a"], t["b"], t["next"], t["link"], t["taken"], t["redirect"], t["misaligned"], t["illegal"], t["after"])); pc = t["after"]
for i in range(1, 32): pre(i, i32())
for op in range(128): use(r.getrandbits(25) << 7 | op)
for i, d in ((5, 7), (6, 7), (7, 8), (10, M - 1), (11, 1), (12, 0x1001), (13, 0x80000000)): pre(i, d)
for f3 in range(8):
    for a, b in ((5, 6), (5, 7), (10, 11), (11, 10), (13, 5)): use(enc_b(64, b, a, f3)); use(enc_b(-64, b, a, f3))
use(enc_j(32, 1)); use(enc_j(-32, 0)); use(enc_i(4, 12, 0, 1, FAMILY["JALR"])); use(enc_i(0, 12, 0, 0, FAMILY["JALR"])); use(enc_i(0, 12, 3, 0, FAMILY["JALR"])); use(enc_j(6, 0)); use(enc_i(0, 0, 0, 0))
for _ in range(1500):
    if r.random() < .3: pre(r.randrange(32), r.choice([i32(), i32() & ~3, reg[r.randrange(32)]]))
    k = r.random(); a, b, d = (r.randrange(32) for _ in range(3))
    use(enc_b(r.randrange(-1024, 1024) * 4, b, a, r.choice(list(RELATION))) if k < .5 else enc_j(r.randrange(-2**20, 2**20 - 2, 2), d) if k < .65 else enc_i(r.randrange(-2048, 2048), a, 0, d, FAMILY["JALR"]) if k < .85 else enc_i(r.randrange(-2048, 2048), a, 0, d))
(out / "slice.txt").write_text("".join(L)); cov.append(("JAL with rd = x0 (integration)", x0))
# program-order trace
P = program_trace(); mem = [PROGRAM.get(4 * i, ("", enc_i(0, 0, 0, 0)))[1] for i in range(32)]
(out / "program.hex").write_text("".join("%08x\n" % w for w in mem)); (out / "program_regs.txt").write_text("".join("%d %08x\n" % x for x in REGS.items()))
(out / "program_trace.txt").write_text("".join("%08x %08x %08x %08x %d%d%d%d %08x %s\n" % (p, w, t["next"], t["link"], t["taken"], t["redirect"], t["misaligned"], t["illegal"], t["after"], n.replace(",", ";").replace("_", " ").replace(" ", "_")) for p, w, n, t in P))
with open(root / "evidence/CH07/control_flow_coverage.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["coverage_point", "result"]); c.writerows(cov)
print(f"seed {SEED}: 300 PC cycles, {len(B)} comparisons, {len(F)} next-address decisions, {len(L)} slice cycles (1500 random instructions), {len(P)} trace steps")
