import csv, random, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / "CH04/model")); sys.path.insert(0, str(root / "CH05/model"))
from alu_model import alu
from regfile_model import RegFile
from rv32i import *
out = root / "evidence/CH06/vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); cov = {}
base = [0x00C283B3, 0x40C283B3, 0x003100B3, 0xFFF30293, 0x00C2A423, 0x00C28863, 0x123453B7, 0x001000EF, 0x00012083, 0x00000013, 0, 0xFFFFFFFF]
W = base + [w ^ (1 << i) for w in base[:4] for i in range(32)] + [enc_r(0, 0, i, (i + 11) % 32, (i + 22) % 32) for i in range(32)] + [r.getrandbits(32) for _ in range(500)]
(out / "fields.txt").write_text("".join("%08x %02x %d %x %d %d %02x\n" % (w, *fields(w).values()) for w in W))
for k in ("rd", "rs1", "rs2"): cov[f"{k}: register indices seen"] = f"{len({fields(w)[k] for w in W})} of 32"
# immediates: the value comes from the semantic choice, the word from the encoder
E = []; lim = dict(I=(-2048, 2047, 1), S=(-2048, 2047, 1), B=(-4096, 4094, 2), U=(0, 0xFFFFF, 1), J=(-2**20, 2**20 - 2, 2))
mk = dict(I=lambda v: enc_i(v, r.randrange(32), 0, r.randrange(32)), S=lambda v: enc_s(v, r.randrange(32), r.randrange(32), 2), B=lambda v: enc_b(v, r.randrange(32), r.randrange(32), 0), U=lambda v: enc_u(v, r.randrange(32)), J=lambda v: enc_j(v, r.randrange(32)))
for n, k in enumerate("ISBUJ"):
    lo, hi, st = lim[k]; vals = [lo, hi, 0, st, lo + st, hi - st] + ([-st] if lo < 0 else [0x80000]) + [st << i for i in range(20) if st << i <= hi] + [r.randrange(lo, hi + 1, st) for _ in range(120)]
    for v in vals: w = mk[k](v); e = v * 4096 % 2**32 if k == "U" else v % 2**32; assert immediate(w, k) == e, "encoder and decoder disagree"; E.append((w, n, e, 0))
    cov[f"{k} immediates: negative / positive / minimum / maximum"] = f"{sum(v < 0 for v in vals)} / {sum(v > 0 for v in vals)} / {'yes' if lo in vals else 'no'} / {'yes' if hi in vals else 'no'}"
E += [(r.getrandbits(32), k, 0, 1) for k in (5, 6, 7) for _ in range(20)]
(out / "imm.txt").write_text("".join("%08x %d %08x %d\n" % x for x in E))
D = {n: [(o, f3, f7, *arithmetic(o, f3, f7)) for f7 in range(128) for f3 in range(8)] for n, o in (("op", OP), ("imm", OP_IMM))}
other = [(o, f3, f7, *arithmetic(o, f3, f7)) for o in range(128) if o not in (OP, OP_IMM) for f3 in range(8) for f7 in (0, 32, 1, 127)]
for n in D: (out / f"decode_{n}.txt").write_text("".join("%02x %x %02x %x %d %d %d\n" % x for x in D[n] + (other if n == "op" else [])))
with open(out / "arithmetic_oracle.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow("opcode,funct3,funct7,alu_code,operand_b_is_imm,valid,illegal".split(",")); c.writerows((f"{x[0]:07b}", f"{x[1]:03b}", f"{x[2]:07b}", *x[3:]) for n in D for x in D[n])
cov["OP: legal / malformed combinations"] = f"{sum(x[5] for x in D['op'])} / {sum(x[6] for x in D['op'])}"; cov["OP-IMM: legal / malformed combinations"] = f"{sum(x[5] for x in D['imm'])} / {sum(x[6] for x in D['imm'])}"
cov["Frozen ALU codes reached"] = f"{len({x[3] for n in D for x in D[n] if x[5]})} of 10"; cov["Other opcodes tested, none valid or illegal"] = f"{len({x[0] for x in other})} of 126"
# slice: semantic record -> encoder -> RTL
rf = RegFile(); L = []
def pre(i, d): rf.write(1, i, d); L.append("1 %d %08x 00000000 0 0 0 0 0 0 0 0 0 0\n" % (i, d))
def use(w, rd, a, c, code, imm, v, ill): p, q = rf.read_pair(a, c); L.append("0 0 0 %08x %d %d %d %x %d %d %d %08x %08x %08x\n" % (w, rd, a, c, code, imm, v, ill, p, q, alu(code, p, q)["result"]))
for i in range(1, 32): pre(i, r.getrandbits(32))
for i, d in ((5, 7), (12, 11), (3, 0xFFFFFFFF), (4, 0x80000000), (11, 4)): pre(i, d)
for n, (f3, f7, c) in R_OPS.items(): use(enc_r(f3, f7, 7, 5, 12), 7, 5, 12, c, 0, 1, 0)
for n in ("srl", "sra", "slt", "sltu"): f3, f7, c = R_OPS[n]; use(enc_r(f3, f7, 7, 4, 11), 7, 4, 11, c, 0, 1, 0)
use(enc_r(0, 0, 5, 5, 12), 5, 5, 12, 0, 0, 1, 0); use(enc_r(0, 0, 7, 5, 12), 7, 5, 12, 0, 0, 1, 0)         # rd = x5 must not change x5
use(enc_r(0, 1, 7, 5, 12), 7, 5, 12, 0, 0, 0, 1)                                                           # malformed funct7
for _ in range(700):
    rd, a, c = (r.randrange(32) for _ in range(3))
    if r.random() < .7: f3, f7, code = r.choice(list(R_OPS.values())); use(enc_r(f3, f7, rd, a, c), rd, a, c, code, 0, 1, 0)
    else:
        f3, f7, code = r.choice(list(I_OPS.values())); im = r.randrange(-2048, 2048) if f7 is None else f7 * 32 + c
        use(enc_i(im, a, f3, rd), rd, a, im % 32, code, 1, 1, 0)
(out / "slice.txt").write_text("".join(L))
with open(root / "evidence/CH06/decode_coverage.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["coverage_point", "result"]); c.writerows(cov.items())
print(f"seed {SEED}: {len(W)} field words, {len(E)} immediates, {len(D['op']) + len(other)} OP and other decodes, {len(D['imm'])} OP-IMM decodes, {len(L)} slice cycles (700 random round trips)")
