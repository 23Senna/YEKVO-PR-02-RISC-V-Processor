"""RV32I instruction table for whole programs: encode, decode and a small assembler.
Written from the RISC-V instruction formats, without the Chapter 6 to 10 models. Those models, the GNU assembler and Spike check it."""
import re
M = 1 << 32
u32 = lambda v: v % M
s32 = lambda v: (v % M) - M if v % M >= M // 2 else v % M
# name: format, opcode, funct3, funct7
OPS = dict(
    add=("R", 0x33, 0, 0), sub=("R", 0x33, 0, 32), sll=("R", 0x33, 1, 0), slt=("R", 0x33, 2, 0), sltu=("R", 0x33, 3, 0), xor=("R", 0x33, 4, 0), srl=("R", 0x33, 5, 0), sra=("R", 0x33, 5, 32), **{"or": ("R", 0x33, 6, 0), "and": ("R", 0x33, 7, 0)},
    addi=("I", 0x13, 0, None), slti=("I", 0x13, 2, None), sltiu=("I", 0x13, 3, None), xori=("I", 0x13, 4, None), ori=("I", 0x13, 6, None), andi=("I", 0x13, 7, None),
    slli=("SH", 0x13, 1, 0), srli=("SH", 0x13, 5, 0), srai=("SH", 0x13, 5, 32), lui=("U", 0x37, None, None), auipc=("U", 0x17, None, None), jal=("J", 0x6F, None, None), jalr=("I", 0x67, 0, None),
    beq=("B", 0x63, 0, None), bne=("B", 0x63, 1, None), blt=("B", 0x63, 4, None), bge=("B", 0x63, 5, None), bltu=("B", 0x63, 6, None), bgeu=("B", 0x63, 7, None),
    lb=("I", 0x03, 0, None), lh=("I", 0x03, 1, None), lw=("I", 0x03, 2, None), lbu=("I", 0x03, 4, None), lhu=("I", 0x03, 5, None), sb=("S", 0x23, 0, None), sh=("S", 0x23, 1, None), sw=("S", 0x23, 2, None))
SIZE = dict(lb=1, lh=2, lw=4, lbu=1, lhu=2, sb=1, sh=2, sw=4)
DEFERRED = {"fence": 0x0FF0000F, "ecall": 0x00000073, "ebreak": 0x00100073}
CLASS = {**{n: {"R": "OP", "SH": "OP-IMM", "U": n.upper(), "J": "JAL", "B": "BRANCH", "S": "STORE"}.get(f[0]) or {0x13: "OP-IMM", 0x67: "JALR", 0x03: "LOAD"}[f[1]] for n, f in OPS.items()}}

def encode(name, rd=0, rs1=0, rs2=0, imm=0):
    t, op, f3, f7 = OPS[name]; i = imm % M
    if t == "R": return f7 << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | rd << 7 | op
    if t == "SH": return f7 << 25 | (imm & 31) << 20 | rs1 << 15 | f3 << 12 | rd << 7 | op
    if t == "I": return (i & 0xFFF) << 20 | rs1 << 15 | f3 << 12 | rd << 7 | op
    if t == "S": return (i >> 5 & 127) << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | (i & 31) << 7 | op
    if t == "B": return (i >> 12 & 1) << 31 | (i >> 5 & 63) << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | (i >> 1 & 15) << 8 | (i >> 11 & 1) << 7 | op
    if t == "U": return (imm & 0xFFFFF) << 12 | rd << 7 | op                       # imm is the 20-bit field, as in assembly
    return (i >> 20 & 1) << 31 | (i >> 1 & 1023) << 21 | (i >> 11 & 1) << 20 | (i >> 12 & 255) << 12 | rd << 7 | op

def decode(w):
    """dict(status, name, rd, rs1, rs2, imm). status is supported, deferred or illegal (encoding only)."""
    op, rd, f3, a, b, f7 = w & 127, w >> 7 & 31, w >> 12 & 7, w >> 15 & 31, w >> 20 & 31, w >> 25; d = dict(status="illegal", name=None, rd=rd, rs1=a, rs2=b, imm=0)
    if op in (0x0F, 0x73): return dict(d, status="deferred")
    for n, (t, o, g, h) in OPS.items():
        if o == op and g in (None, f3) and h in (None, f7):
            se = lambda v, k: v - (1 << k) if v >> (k - 1) else v
            imm = {"R": 0, "SH": b, "I": se(w >> 20, 12), "S": se(f7 << 5 | rd, 12), "U": w & 0xFFFFF000, "B": se((w >> 31) << 12 | (w >> 7 & 1) << 11 | (w >> 25 & 63) << 5 | (w >> 8 & 15) << 1, 13),
                   "J": se((w >> 31) << 20 | (w >> 12 & 255) << 12 | (w >> 20 & 1) << 11 | (w >> 21 & 1023) << 1, 21)}[t]
            return dict(d, status="supported", name=n, imm=imm)
    return d

def text(w):
    """Assembly text of one word; branch and jump targets relative to the instruction (.+8)."""
    d = decode(w); n = d["name"]
    if n is None: return next((k for k, v in DEFERRED.items() if v == w), f".word 0x{w:08x}")
    t = OPS[n][0]; x = lambda k: f"x{d[k]}"
    if t == "R": return f"{n} {x('rd')},{x('rs1')},{x('rs2')}"
    if n in SIZE: return f"{n} {x('rs2' if t == 'S' else 'rd')},{d['imm']}({x('rs1')})"
    if t in ("I", "SH"): return f"{n} {x('rd')},{d['imm']}({x('rs1')})" if n == "jalr" else f"{n} {x('rd')},{x('rs1')},{d['imm']}"
    if t == "U": return f"{n} {x('rd')},0x{d['imm'] >> 12:x}"
    return f"{n} {x('rd')},.{d['imm']:+d}" if t == "J" else f"{n} {x('rs1')},{x('rs2')},.{d['imm']:+d}"

def assemble(src):
    """Assemble lines at address 0. Labels, .word, .org and '#' comments are allowed. Returns {address: word}."""
    L = [re.sub(r"#.*", "", l).strip() for l in (src.splitlines() if isinstance(src, str) else src)]; lab = {}; items = []; pc = 0
    for l in L:
        while m := re.match(r"(\w+):\s*(.*)", l): lab[m[1]] = pc; l = m[2]
        if not l: continue
        if l.startswith(".org"): pc = int(l.split()[1], 0); continue
        items.append((pc, l)); pc += 4
    out = {}
    for pc, l in items:
        n, _, rest = l.partition(" "); a = [q.strip() for q in rest.split(",")] if rest.strip() else []
        if n == ".word": out[pc] = int(a[0], 0) % M; continue
        if n in DEFERRED: out[pc] = DEFERRED[n]; continue
        r = lambda q: int(q[1:]); v = lambda q: (lab[q] - pc) if q in lab else int(q[1:]) if q[0] == "." else int(q, 0); t = OPS[n][0]
        if n in SIZE or n == "jalr": i, b = re.match(r"(-?\w+)\((x\d+)\)", a[1]).groups(); k = dict(rs1=r(b), imm=int(i, 0)); k["rs2" if t == "S" else "rd"] = r(a[0])
        elif t == "R": k = dict(rd=r(a[0]), rs1=r(a[1]), rs2=r(a[2]))
        elif t in ("I", "SH"): k = dict(rd=r(a[0]), rs1=r(a[1]), imm=v(a[2]))
        elif t == "B": k = dict(rs1=r(a[0]), rs2=r(a[1]), imm=v(a[2]))
        else: k = dict(rd=r(a[0]), imm=v(a[1]))
        out[pc] = encode(n, **k)
    return out
