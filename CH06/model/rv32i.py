"""Chapter 6 instruction oracle, written from the RV32I format tables.
Encoder: joins binary text fields. Decoder: sums bit weights. They share no bit-slicing code."""
SEED = 20261229
OP, OP_IMM = 0b0110011, 0b0010011
FAMILY = dict(OP=0b0110011, OP_IMM=0b0010011, LOAD=0b0000011, STORE=0b0100011, BRANCH=0b1100011, JALR=0b1100111, JAL=0b1101111, LUI=0b0110111, AUIPC=0b0010111, MISC_MEM=0b0001111, SYSTEM=0b1110011)
# name: (funct3, funct7, frozen ALU code)
R_OPS = dict(add=(0,0,0), sub=(0,32,1), **{"and": (7,0,2), "or": (6,0,3)}, xor=(4,0,4), sll=(1,0,5), srl=(5,0,6), sra=(5,32,7), slt=(2,0,8), sltu=(3,0,9))
I_OPS = dict(addi=(0,None,0), slti=(2,None,8), sltiu=(3,None,9), xori=(4,None,4), ori=(6,None,3), andi=(7,None,2), slli=(1,0,5), srli=(5,0,6), srai=(5,32,7))
def b(v, n):
    if not -(1 << n) < v < 1 << n: raise ValueError("field range")
    return format(v % (1 << n), f"0{n}b")
def word(*parts):
    s = "".join(parts); assert len(s) == 32; return int(s, 2)
def enc_r(f3, f7, rd, rs1, rs2, op=OP): return word(b(f7,7), b(rs2,5), b(rs1,5), b(f3,3), b(rd,5), b(op,7))
def enc_i(imm, rs1, f3, rd, op=OP_IMM): return word(b(imm,12), b(rs1,5), b(f3,3), b(rd,5), b(op,7))
def enc_s(imm, rs2, rs1, f3, op=0b0100011): t = b(imm,12); return word(t[:7], b(rs2,5), b(rs1,5), b(f3,3), t[7:], b(op,7))
def enc_b(imm, rs2, rs1, f3, op=0b1100011):
    if imm % 2: raise ValueError("odd offset")
    t = b(imm,13); return word(t[0], t[2:8], b(rs2,5), b(rs1,5), b(f3,3), t[8:12], t[1], b(op,7))       # imm[12|10:5] ... imm[4:1|11]
def enc_u(imm20, rd, op=0b0110111): return word(b(imm20,20), b(rd,5), b(op,7))
def enc_j(imm, rd, op=0b1101111):
    if imm % 2: raise ValueError("odd offset")
    t = b(imm,21); return word(t[0], t[10:20], t[9], t[1:9], b(rd,5), b(op,7))                           # imm[20|10:1|11|19:12]
def bit(w, i): return w // 2 ** i % 2
def fields(w): return dict(opcode=w % 128, rd=w // 2**7 % 32, funct3=w // 2**12 % 8, rs1=w // 2**15 % 32, rs2=w // 2**20 % 32, funct7=w // 2**25)
# instruction bit -> weight in the immediate; bit 31 carries the sign
WEIGHT = dict(I={**{20 + i: 2**i for i in range(11)}, 31: -2**11}, S={**{7 + i: 2**i for i in range(5)}, **{25 + i: 2**(5 + i) for i in range(6)}, 31: -2**11},
              B={**{8 + i: 2**(1 + i) for i in range(4)}, **{25 + i: 2**(5 + i) for i in range(6)}, 7: 2**11, 31: -2**12},
              U={i: 2**i for i in range(12, 32)}, J={**{21 + i: 2**(1 + i) for i in range(10)}, 20: 2**11, **{i: 2**i for i in range(12, 20)}, 31: -2**20})
def immediate(w, kind): return sum(bit(w, i) * k for i, k in WEIGHT[kind].items()) % 2**32
def signed(x): return x - 2**32 if x >= 2**31 else x
def arithmetic(opcode, f3, f7):
    """(ALU code, operand B is immediate, valid, illegal)"""
    if opcode not in (OP, OP_IMM): return 0, 0, 0, 0
    imm = int(opcode == OP_IMM)
    hit = [c for g, h, c in (I_OPS if imm else R_OPS).values() if g == f3 and h in (None, f7)]
    return (hit[0], imm, 1, 0) if hit else (0, imm, 0, 1)
