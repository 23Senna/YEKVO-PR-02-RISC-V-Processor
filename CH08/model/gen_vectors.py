import csv, itertools, random
from pathlib import Path
from datapath_oracle import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH08"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); i32 = lambda: r.getrandbits(32)
word = lambda: r.choice([i32(), i32(), r.choice([0, 1, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF])])
# single selectors: fixed book values, then seeded random values
A = [(0x11223344, 0x100, s) for s in range(4)] + [(i32(), i32(), s) for _ in range(300) for s in range(4)]
(out / "sel_a.txt").write_text("".join("%08x %08x %d %08x %d\n" % (a, p, s, *(lambda q: (q["a"], q["illegal"]))(route(a, 0, p, 0, 0, s, 0, 0))) for a, p, s in A))
B = [(0xB, 0xFFFFFFFC, s) for s in (0, 1)] + [(i32(), i32(), s) for _ in range(1000) for s in (0, 1)]
(out / "sel_b.txt").write_text("".join("%08x %08x %d %08x\n" % (a, i, s, route(0, a, 0, i, 0, 0, s, 0)["b"]) for a, i, s in B))
W = [(0x11111111, 0x22222222, 0x33333333, s) for s in range(4)] + [(i32(), i32(), i32(), s) for _ in range(300) for s in range(4)]
(out / "sel_wb.txt").write_text("".join("%08x %08x %08x %d %08x %d\n" % (a, l, i, s, {0: a, 1: l, 2: i}.get(s, 0), s == 3) for a, l, i, s in W))
# datapath: preload, directed routes, then 10,000 random transactions
f = RegFile(); L = []; T = []
def tx(note, pc, a1, a2, rd, imm, op, a, b, w, we):
    q = transact(f, pc, a1, a2, rd, imm, op, a, b, w, we); T.append((a1, a2, rd, imm, op, a, b, w, we, q))
    L.append("%08x %d %d %d %08x %x %d %d %d %d %08x %08x %08x %08x %08x %08x %d%d%d%d %d %08x %s\n" % (pc, a1, a2, rd, imm, op, a, b, w, we, q["d1"], q["d2"], q["a"], q["b"], q["alu"], q["wb"], *q["flags"], q["illegal"], q["after"], note))
for i in range(1, 32): tx("-", 0, 0, 0, i, {5: 7, 12: 11, 6: 3}.get(i, i32()), 0, 0, 0, 2, 1)
tx("OP_ADD", 0x40, 5, 12, 7, i32(), 0, 0, 0, 0, 1); tx("OP-IMM_ADDI", 0x44, 5, 12, 7, 12, 0, 0, 1, 0, 1); tx("AUIPC", 0x1000, 5, 12, 9, 0x12000, 0, 1, 1, 0, 1); tx("LUI", 0x48, 5, 12, 10, 0x12345000, 0, 0, 0, 2, 1); tx("JAL_link", 0x200, 5, 12, 1, 0x20, 0, 0, 0, 1, 1)
tx("rd=rs1", 0x50, 5, 6, 5, 0, 0, 0, 0, 0, 1); tx("rd=rs2", 0x54, 5, 6, 6, 0, 0, 0, 0, 0, 1); tx("rd=x0", 0x58, 5, 6, 0, 0, 0, 0, 0, 0, 1); tx("rd=x0_rs1=x0", 0x5C, 0, 6, 0, 0x55, 0, 0, 1, 0, 1)
tx("ALU-A_code_2", 0x60, 5, 6, 7, 1, 0, 2, 1, 0, 1); tx("ALU-A_code_3", 0x64, 5, 6, 7, 1, 0, 3, 1, 0, 1); tx("WB_code_3", 0x68, 5, 6, 7, 1, 0, 0, 1, 3, 1); tx("ALU_code_12", 0x6C, 5, 6, 7, 1, 12, 0, 1, 0, 1); tx("write_disabled", 0x70, 5, 6, 7, 1, 0, 0, 1, 0, 0)
for op in range(10): tx("-", 0x80 + 4 * op, 5, 12, 20 + op, 3, op, 0, 0, 0, 1)
for _ in range(10000):
    a1, a2 = r.randrange(32), r.randrange(32); rd = r.choice([a1, a2, 0, *[r.randrange(32)] * 5]); a1 = 0 if rd == 0 and r.random() < .3 else a1
    tx("-", i32() & ~3, a1, a2, rd, word(), r.randrange(10) if r.random() < .95 else r.randrange(10, 16), r.randrange(2) if r.random() < .95 else r.choice((2, 3)), r.randrange(2), r.randrange(3) if r.random() < .95 else 3, int(r.random() < .85))
(out / "datapath.txt").write_text("".join(L)); (out / "datapath_final.txt").write_text("".join("%08x\n" % f.read(i) for i in range(32)))
# coverage of the datapath campaign
n = lambda p: sum(bool(p(*t)) for t in T); C = [("ALU-A source: rs1 / PC", f"{n(lambda a1,a2,rd,i,op,a,b,w,we,q: a == 0)} / {n(lambda a1,a2,rd,i,op,a,b,w,we,q: a == 1)}"), ("ALU-B source: rs2 / immediate", f"{n(lambda *t: t[6] == 0)} / {n(lambda *t: t[6] == 1)}"),
    ("Write-back source: ALU / PC + 4 / immediate", " / ".join(str(n(lambda *t: t[7] == k)) for k in range(3))), ("Invalid ALU-A code / invalid write-back code", f"{n(lambda *t: t[5] > 1)} / {n(lambda *t: t[7] == 3)}"),
    ("rd = rs1 / rd = rs2 / rd = x0", f"{n(lambda *t: t[2] == t[0] != 0)} / {n(lambda *t: t[2] == t[1] != 0)} / {n(lambda *t: t[2] == 0)}"), ("Write enabled / disabled, legal control", f"{n(lambda *t: t[8] and not t[9]['illegal'])} / {n(lambda *t: not t[8] and not t[9]['illegal'])}"),
    ("PC route with positive / negative immediate", f"{n(lambda *t: t[5] == 1 and t[6] and 0 < t[3] < M // 2)} / {n(lambda *t: t[5] == 1 and t[6] and t[3] >= M // 2)}")]
S = [{(t[5], t[6]) for t in T if t[5] < 2}, {(t[7], t[8]) for t in T if t[7] < 3}, {("rs1" if t[2] == t[0] else "rs2" if t[2] == t[1] else "x0" if not t[2] else "none", t[7]) for t in T if t[7] < 3}, {(t[4], t[5], t[6]) for t in T if t[4] < 10 and t[5] < 2 and not t[9]["illegal"]}]
C += [(k, f"{len(s)} of {m} combinations") for k, s, m in zip(("ALU-A source x ALU-B source", "Write-back source x write enable", "rd alias class x write-back source", "ALU operation x operand pair"), S, (4, 6, 12, 40))]
assert [len(s) for s in S] == [4, 6, 12, 40]
with open(ev / "route_coverage.csv", "w", newline="") as g: c = csv.writer(g, lineterminator="\n"); c.writerow(["coverage_point", "result"]); c.writerows(C)
# controlled slice: the mini-project, then random instructions with hand-derived class controls
m = Machine(); L = []
def use(note, w, c, commit=1):
    q = m.step(w, c, commit); L.append("%08x %d %x %d %d %d %d %d%d%d %d %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %d%d%d%d %d %08x %08x %s\n" % (w, c["kind"], c["op"], c["a"], c["b"], c["wb"], c["we"], *(int(c["cf"] == k) for k in ("branch", "jal", "jalr")), commit,
        q["pc"], q["imm"], q["d1"], q["d2"], q["a"], q["b"], q["alu"], q["wb"], q["next"], q["link"], q["taken"], q["redirect"], q["misaligned"], q["illegal"], q["commit"], q["pc_after"], q["after"] or 0, note)); return q
for note, w, c in (("preload_x5", enc_i(7, 0, 0, 5), ROUTE["OP_IMM"]), ("preload_x12", enc_i(11, 0, 0, 12), ROUTE["OP_IMM"]), ("preload_x6", enc_i(3, 0, 0, 6), ROUTE["OP_IMM"]), ("1_ADD", enc_r(0, 0, 7, 5, 12), ROUTE["OP"]), ("2_ADDI", enc_i(4, 7, 0, 8), ROUTE["OP_IMM"]), ("3_AUIPC", enc_u(0x12, 9, 0x17), ROUTE["AUIPC"]),
    ("4_LUI", enc_u(0x12345, 10), ROUTE["LUI"]), ("5_JAL", enc_j(8, 1), ROUTE["JAL"]), ("6_ADD_rd=rs1", enc_r(0, 0, 5, 5, 6), ROUTE["OP"]), ("7_ADD_rd=x0", enc_r(0, 0, 0, 5, 6), ROUTE["OP"]), ("8_wb_sel_3", enc_r(0, 0, 7, 5, 6), ctl(wb=3))): use(note, w, c)
for i in range(1, 32): v = i32(); use("-", enc_u(v >> 12, i), ROUTE["LUI"]); use("-", enc_i(v & 0xFFF, i, 0, i), ROUTE["OP_IMM"])
use("misaligned_JAL", enc_j(6, 1), ROUTE["JAL"]); use("rd=x0_rs1=x0", enc_i(5, 0, 0, 0), ROUTE["OP_IMM"]); use("no_commit", enc_i(5, 0, 0, 3), ROUTE["OP_IMM"], 0)
for _ in range(4000):
    k = r.choice(list(ROUTE)); d, a, b = r.randrange(32), r.randrange(32), r.randrange(32); d = r.choice([d, d, a, b]); c = dict(ROUTE[k]); op = r.randrange(10)
    w = enc_r(0, 0, d, a, b) if k == "OP" else enc_i(r.randrange(-2048, 2048), a, 0, d) if k in ("OP_IMM", "JALR") else enc_u(r.getrandbits(20), d) if k in ("LUI", "AUIPC") else enc_j(r.randrange(-2**18, 2**18) * 4, d) if k == "JAL" else enc_b(r.randrange(-1024, 1024) * 4, b, a, r.choice(list(RELATION)))
    if k in ("OP", "OP_IMM"): c["op"] = op
    x = r.random()
    if x < .01: c["a"] = r.choice((2, 3))
    elif x < .02: c["wb"] = 3
    elif x < .03: c["op"] = r.randrange(10, 16)
    elif x < .04: c["kind"] = r.randrange(5, 8)
    elif x < .05: c["we"] = 0
    use("-", w, c, int(r.random() < .97))
(out / "slice.txt").write_text("".join(L)); (out / "slice_final.txt").write_text("".join("%08x\n" % m.f.read(i) for i in range(32)))
print(f"seed {SEED}: {len(A)} ALU-A, {len(B)} ALU-B and {len(W)} write-back selections, {len(T)} datapath transactions (10000 random), {len(L)} slice instructions (4000 random)")
