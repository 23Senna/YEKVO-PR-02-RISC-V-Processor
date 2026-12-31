import csv
from pathlib import Path
from control_oracle import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH09"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); i32 = lambda: r.getrandbits(32)
pack = lambda c: "%x %x %x %x %x %x %d%d%d %d%d%d" % tuple(c[k] for k in FIELDS)
# all 65,536 control-unit inputs
(out / "control_all.txt").write_text("".join("%02x %d %x %d %d %s\n" % (o, f, op, v, i, pack(control(o, f, v, i, op))) for o in range(128) for f in range(8) for v in (0, 1) for i in (0, 1) for op in range(16)))
LINE = "%d %08x %s %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %d%d %d %08x %08x %s\n"; H = {}
def line(w, q, run=1, note="-"):
    c = q["control"]; H[(q["cls"], [k for k in ("supported", "deferred", "illegal") if c[k]][0])] = H.get((q["cls"], [k for k in ("supported", "deferred", "illegal") if c[k]][0]), 0) + 1
    return LINE % (run, w, pack(c), q["pc"], q["imm"], q["d1"], q["d2"], q["a"], q["b"], q["alu"], q["wb"], q["next"], q["link"], q["taken"], q["misaligned"], q["commit"], q["pc_after"], q["after"] or 0, note)
def stream(name, words, seed_regs):
    m = Core(); L = []; T = []
    for i in range(1, 32): v = seed_regs.get(i, i32()); hi = ((v + 0x800) >> 12) & 0xFFFFF; lo = (v - (hi << 12)) & 0xFFF; [L.append(line(w, m.step(w))) for w in (enc_u(hi, i), enc_i(lo, i, 0, i))]
    for note, w in words: run = 0 if note == "-" and r.random() < .03 else 1; q = m.step(w, run); T.append((w, q)); L.append(line(w, q, run, note))
    (out / f"{name}.txt").write_text("".join(L)); (out / f"{name}_final.txt").write_text("".join("%08x\n" % m.f.read(i) for i in range(32))); return T
x = lambda: r.randrange(32)
def arith():
    a, b, d = x(), x(), x(); d = r.choice([d, d, a, b, 0]); k = r.random()
    if k < .45: v = r.choice(list(R_OPS.values())); return enc_r(v[0], v[1], d, a, b)
    if k < .8: f3, f7, _ = r.choice(list(I_OPS.values())); return enc_i(r.randrange(-2048, 2048) if f7 is None else f7 * 32 + r.randrange(32), a, f3, d)
    return enc_u(r.getrandbits(20), d, r.choice((0x37, 0x17)))
def flow():
    a, b, d = x(), x(), x(); k = r.random()
    if k < .7: return enc_b(r.randrange(-1024, 1024) * 4, r.choice([b, a]), a, r.choice(list(RELATION)))
    return enc_j(r.randrange(-2**18, 2**18) * 4, d) if k < .85 else enc_i(r.randrange(-2048, 2048), a, 0, d, FAMILY["JALR"])
def other(): return r.choice([enc_i(r.randrange(-2048, 2048), x(), r.choice((0, 1, 2, 4, 5)), x(), FAMILY["LOAD"]), enc_s(r.randrange(-2048, 2048), x(), x(), r.randrange(3)), 0x0FF0000F, 0x73, 0x100073, enc_i(4, x(), r.randrange(1, 8), x(), FAMILY["JALR"]), enc_b(8, x(), x(), r.choice((2, 3))), enc_r(r.randrange(8), 1, x(), x(), x()), r.getrandbits(25) << 7 | 0x0B])
G = {5: 7, 12: 11, 6: 3, 8: 0xFFFFFFFF, 9: 1}
A = [("ADD", 0x00C283B3), ("ADDI", 0x00C28393), ("LUI", 0x12345537), ("AUIPC", 0x12345517), ("rd=rs1", enc_r(0, 0, 5, 5, 6)), ("rd=rs2", enc_r(0, 0, 6, 5, 6)), ("rd=x0", enc_r(0, 0, 0, 5, 6)), ("LUI_rd=x0", enc_u(1, 0))]
A += [(n, enc_r(*v[:2], 20, 8, 9)) for n, v in R_OPS.items()] + [(n, enc_i(v[1] * 32 + 4 if v[1] is not None else -5, 8, v[0], 21)) for n, v in I_OPS.items()]
TA = stream("routes", A + [("-", arith() if r.random() < .9 else other()) for _ in range(3000)], G); N = {v: k for k, v in ((n, f) for f, (n, _) in RELATION.items())}
F = [(f"{n}_{t}", enc_b(16, b, a, f3)) for f3, (n, fn) in RELATION.items() for t, (a, b) in (("taken", next(p for p in ((8, 8), (8, 9), (9, 8)) if fn(G[p[0]], G[p[1]]))), ("not_taken", next(p for p in ((8, 9), (9, 8), (8, 8)) if not fn(G[p[0]], G[p[1]]))))]
F += [("JAL", 0x020000EF), ("JALR", enc_i(9, 12, 0, 1, FAMILY["JALR"])), ("JAL_backward", enc_j(-16, 7)), ("JALR_funct3_001", enc_i(8, 5, 1, 1, FAMILY["JALR"])), ("BRANCH_funct3_010", enc_b(8, 5, 5, 2)), ("BRANCH_bits_11:7_=_x16", 0x00C28863), ("LW", 0x00C2A503)]
TF = stream("flow", F + [("-", flow() if r.random() < .85 else other() if r.random() < .5 else arith()) for _ in range(3000)], G)
# mini-project program and the seeded random program, fetched by PC
def program(name, mem, steps, size):
    (out / f"{name}.hex").write_text("".join("%08x\n" % mem.get(4 * i, 0) for i in range(size))); (out / f"{name}_trace.txt").write_text("".join(line(w, q, 1, note) for note, w, q in steps))
m, S = run_program(2); program("mini", {p: w for p, _, w in PROGRAM}, [(t.replace(" ", "_").replace(",", ";"), w, q) for t, w, q in S], 32)
mem, m, S = random_program(3000); program("random", mem, [("-", w, q) for w, q in S], 4096)
cov = [(f"{k}, {s}", n) for (k, s), n in sorted(H.items())]; Z = [q for _, q in TA + TF] + [q for _, q in S]; al = [(w, q) for w, q in TA + S if q["commit"]]
cov += [(f"{v[0]} taken / not taken", f"{sum(q['control']['branch'] and q['taken'] and fields(w)['funct3'] == k for w, q in TF + S)} / {sum(q['control']['branch'] and not q['taken'] and fields(w)['funct3'] == k for w, q in TF + S)}") for k, v in RELATION.items()]
cov += [("OP functions / OP-IMM functions used", f"{len({(fields(w)['funct3'], fields(w)['funct7']) for w, q in TA if q['cls'] == 'OP' and q['control']['supported']})} of 10 / {len({(fields(w)['funct3'], fields(w)['funct7'] if fields(w)['funct3'] in (1, 5) else 0) for w, q in TA if q['cls'] == 'OP_IMM' and q['control']['supported']})} of 9"),
        ("rd = x0 / rd = rs1 / rd = rs2 with a write", " / ".join(str(sum(f(fields(w)) for w, q in al)) for f in (lambda z: z["rd"] == 0, lambda z: z["rd"] == z["rs1"], lambda z: z["rd"] == z["rs2"])))]
with open(ev / "control_coverage.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["coverage_point", "result"]); c.writerows(cov)
back = sum(q["next"] < q["pc"] for _, q in S); print(f"seed {SEED}: 65536 control inputs, {len(TA)} route and {len(TF)} control-flow instructions, {len(S)} instructions in the random program ({back} backward jumps), 13 + 2 mini-project steps")
