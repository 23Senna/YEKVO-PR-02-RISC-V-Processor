"""Chapter 9 control oracle: one table row per instruction class, taken from the HDS. Arithmetic decode comes from the Chapter 6 oracle, state from the Chapter 8 oracle."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH08/model"))
from datapath_oracle import *
SEED = 20261231; FIELDS = ("imm_kind", "alu_op", "a_sel", "b_sel", "wb_sel", "rf_we", "branch", "jal", "jalr", "supported", "deferred", "illegal")
SAFE = dict(zip(FIELDS, (0,) * 12)); NAME = {v: k for k, v in FAMILY.items()}
ROW = dict(OP=dict(rf_we=1), OP_IMM=dict(b_sel=1, rf_we=1), LUI=dict(imm_kind=3, wb_sel=2, rf_we=1), AUIPC=dict(imm_kind=3, a_sel=1, b_sel=1, rf_we=1), JAL=dict(imm_kind=4, wb_sel=1, rf_we=1, jal=1), JALR=dict(wb_sel=1, rf_we=1, jalr=1), BRANCH=dict(imm_kind=2, branch=1))
WAIT = dict(LOAD=dict(), STORE=dict(imm_kind=1), MISC_MEM=dict(), SYSTEM=dict())            # valid RV32I, executed in a later chapter
KEEP = dict(OP_IMM=("b_sel",), BRANCH=("imm_kind",))                                      # routes that stay visible when the function field is wrong
def control(opcode, f3, valid=0, illegal=0, op=0):
    k = NAME.get(opcode)
    if k in WAIT: return {**SAFE, **WAIT[k], "deferred": 1}
    good = k in ROW and (bool(valid) and not illegal if k in ("OP", "OP_IMM") else f3 == 0 if k == "JALR" else f3 in RELATION if k == "BRANCH" else True)
    if not good: return {**SAFE, **{x: ROW[k][x] for x in KEEP.get(k, ())}, "illegal": 1}
    return {**SAFE, **ROW[k], "alu_op": op if k in ("OP", "OP_IMM") else 0, "supported": 1}
def decode(word):
    f = fields(word); op, _, v, i = arithmetic(f["opcode"], f["funct3"], f["funct7"]); return control(f["opcode"], f["funct3"], v, i, op)
class Core(Machine):
    """Instruction-driven non-memory core. Only a supported instruction commits."""
    def step(self, word, run=1):
        c = decode(word); cf = next((k for k in ("branch", "jal", "jalr") if c[k]), None)
        r = super().step(word, dict(kind=c["imm_kind"], op=c["alu_op"], a=c["a_sel"], b=c["b_sel"], wb=c["wb_sel"], we=c["rf_we"], cf=cf), run and c["supported"]); r["control"] = c; r["cls"] = NAME.get(fields(word)["opcode"], "unknown"); return r
E = lambda *a: enc_i(*a)
PROGRAM = [(0x00, "lui x1,0x10", enc_u(0x10, 1)), (0x04, "addi x1,x1,5", E(5, 1, 0, 1)), (0x08, "addi x2,x0,3", E(3, 0, 0, 2)), (0x0C, "add x3,x1,x2", enc_r(0, 0, 3, 1, 2)), (0x10, "sltu x4,x2,x3", enc_r(3, 0, 4, 2, 3)), (0x14, "auipc x5,0", enc_u(0, 5, 0x17)),
           (0x18, "beq x4,x0,+8", enc_b(8, 0, 4, 0)), (0x1C, "addi x6,x0,9", E(9, 0, 0, 6)), (0x20, "jal x7,+8", enc_j(8, 7)), (0x24, "addi x6,x0,1", E(1, 0, 0, 6)), (0x28, "addi x8,x7,0", E(0, 7, 0, 8)), (0x2C, "beq x0,x0,+8", enc_b(8, 0, 0, 0)), (0x30, "addi x6,x0,1", E(1, 0, 0, 6)),
           (0x34, "jalr x9,40(x5)", E(40, 5, 0, 9, FAMILY["JALR"])), (0x38, "addi x6,x0,1", E(1, 0, 0, 6)), (0x3C, "lw x10,12(x5)", E(12, 5, 2, 10, FAMILY["LOAD"]))]
def run_program(extra=1):
    m = Core(); mem = {p: (t, w) for p, t, w in PROGRAM}; out = []
    while extra >= 0: t, w = mem[m.pc]; r = m.step(w); out.append((t, w, r)); extra -= r["control"]["deferred"]
    return m, out
def random_program(n, size=4096, seed=SEED, base=0):
    """All registers are written first, then n supported instructions, each at its own address. Jumps and taken branches go forward and backward to unused addresses."""
    r = random.Random(seed); m = Core(); m.pc = base; mem = {}; out = []; n += 62; x = lambda: r.randrange(32); free = lambda p: p % 4 == 0 and 0 <= p - base < 4 * size - 64 and p not in mem and p + 4 not in mem
    def goal(lo, hi): return next((p for p in (m.pc + 4 * r.randrange(lo // 4, hi // 4) for _ in range(400)) if free(p) and p != m.pc and p != m.pc + 4), None)
    queue = [w for i in range(1, 32) for v in [r.getrandbits(32)] for w in (enc_u(((v + 0x800) >> 12) & 0xFFFFF, i), enc_i(v & 0xFFF, i, 0, i))]
    while len(out) < n:
        pc = m.pc; tight = not free(pc + 4) or (pc + 8) in mem; k = r.random(); w = queue.pop(0) if queue else None; a, b, d = x(), x(), x(); d = r.choice([d, d, d, a, b])
        if w is None and tight: w = enc_j(goal(-16384, 16384) - pc, d)
        if w is None and k < .30: n1 = r.choice(list(R_OPS)); w = enc_r(*R_OPS[n1][:2], d, a, b)
        elif w is None and k < .60: n1 = r.choice(list(I_OPS)); f3, f7, _ = I_OPS[n1]; w = enc_i(r.randrange(-2048, 2048) if f7 is None else f7 * 32 + r.randrange(32), a, f3, d)
        elif w is None and k < .68: w = enc_u(r.getrandbits(20), d)
        elif w is None and k < .76: w = enc_u(r.getrandbits(20), d, 0x17)
        elif w is None and k < .82: t = goal(-8192, 8192); w = enc_j(t - pc, d) if t is not None else None
        elif w is None and k < .87 and free(pc + 8):
            t = goal(-8192, 8192); q = r.randrange(1, 32)
            if t is not None and t != pc + 8: hi = (t + 0x800) >> 12; w = enc_u(hi & 0xFFFFF, q); queue = [enc_i((t - (hi << 12)) & 0xFFF, q, 0, d, FAMILY["JALR"])]
        elif w is None: t = goal(-4000, 4000); b = r.choice([b, b, a]); w = enc_b(t - pc, b, a, r.choice(list(RELATION))) if t is not None else None
        if w is None: continue
        mem[pc] = w; out.append((w, m.step(w))); assert out[-1][1]["control"]["supported"] and not out[-1][1]["misaligned"]
    return mem, m, out
