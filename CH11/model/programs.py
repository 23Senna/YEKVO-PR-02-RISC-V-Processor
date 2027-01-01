"""Directed programs and the random short-program generator. Assembly source is the only input; words come from isa.assemble()."""
import random
from isa import *
from step_model import State, run
SEED = 20270101; FIVE_SEEDS = (1, 2, 3, 4, 5)
A = "addi x1,x0,5\naddi x2,x0,7\nadd x3,x1,x2\nsub x4,x3,x1\nxor x5,x4,x2"
B = "addi x1,x0,0x40\nlui x2,0x11223\naddi x2,x2,0x344\nsw x2,0(x1)\nlb x3,0(x1)\nlbu x4,3(x1)\nlh x5,2(x1)\nlw x6,0(x1)\nlw x0,0(x1)"
C = "addi x1,x0,3\nloop: addi x1,x1,-1\nbne x1,x0,loop\njal x5,done\naddi x6,x0,99   # must be skipped\ndone: addi x7,x0,7"
UTILITY = "jal x0,start\n.org 0x1000\nstart: lw x5,0(x10)\naddi x5,x5,1\nsw x5,0(x11)"                # book 11.1.2: sample + 1
RESET = "addi x1,x1,1\naddi x2,x1,0"                                                              # the first instruction must run exactly once after reset
BOUNDARY = """addi x0,x1,5      # x0 is never written
add x3,x0,x0
add x5,x5,x6      # rd = rs1
sub x6,x5,x6      # rd = rs2
slt x7,x8,x9      # 80000000 and 7FFFFFFF, signed and unsigned
sltu x10,x8,x9
add x11,x9,x9
sub x12,x8,x1
sra x13,x8,x4
srl x14,x8,x4
blt x8,x9,signed
addi x15,x0,1
signed: bltu x8,x9,never
bge x9,x8,ge
addi x15,x0,2
ge: bgeu x9,x8,never
beq x0,x0,eq
addi x15,x0,3
eq: bne x1,x1,never
sb x8,0(x20)
sb x9,1(x20)
sb x1,2(x20)
sb x5,3(x20)
lb x16,1(x20)
lbu x17,1(x20)
sh x9,4(x20)
sh x1,6(x20)
lh x18,4(x20)
lhu x19,6(x20)
lw x21,0(x20)
lw x0,4(x20)
jal x0,over
back: jalr x22,1(x23)   # the lowest target bit is cleared
over: auipc x23,0
addi x23,x23,16
jal x24,back
addi x15,x0,4
end: jalr x0,12(x24)    # jumps over the next instruction to the end
never: addi x31,x0,-1"""
STOPS = {  # name: source, number of supported instructions before the stop
    "ecall": ("addi x3,x0,0x55\necall\naddi x3,x0,1", "deferred"), "ebreak": ("addi x3,x0,0x55\nebreak\naddi x3,x0,1", "deferred"), "fence": ("addi x3,x0,0x55\nfence\naddi x3,x0,1", "deferred"),
    "illegal_funct7": ("addi x3,x0,0x55\n.word 0x022081B3   # mul x3,x1,x2, not in RV32I\naddi x3,x0,1", "illegal"), "illegal_opcode": ("addi x3,x0,0x55\n.word 0x002081FF   # opcode 7F\naddi x3,x0,1", "illegal"), "illegal_store": ("addi x3,x0,0x55\n.word 0x0030B023   # store, funct3 3\naddi x3,x0,1", "illegal"),
    "misaligned_load": ("addi x1,x0,0x42\nlw x3,0(x1)\naddi x3,x0,1", "access_misaligned"), "misaligned_store": ("addi x1,x0,0x40\nsw x3,4(x1)\nsw x3,1(x1)\naddi x3,x0,1", "access_misaligned"), "misaligned_half": ("addi x1,x0,0x41\nsh x3,0(x1)", "access_misaligned"),
    "misaligned_jal": ("addi x3,x0,0x55\njal x3,.+6\naddi x3,x0,1", "target_misaligned"), "misaligned_jalr": ("addi x1,x0,0x40\njalr x3,2(x1)", "target_misaligned"), "misaligned_branch": ("addi x3,x0,0x55\nbeq x0,x0,.+6", "target_misaligned")}
SENTINEL = {0x40: 0xCAFEF00D, 0x44: 0x12345678}

ALU_R, ALU_I, SH, BR = (["add", "sub", "sll", "slt", "sltu", "xor", "srl", "sra", "or", "and"], ["addi", "slti", "sltiu", "xori", "ori", "andi"], ["slli", "srli", "srai"], ["beq", "bne", "blt", "bge", "bltu", "bgeu"])
def random_program(seed, data=0, lo=10, hi=50):
    """Returns (source lines, initial registers). Forward branches, JAL, JALR and counted backward loops, so every program ends.
    x27 and x28 point into the data area (1 KB), x29 counts loops, x30 holds the address of the program start (set by the caller)."""
    r = random.Random(seed); n = r.randrange(lo, hi - 5); special = [0, 1, M - 1, 1 << 31, (1 << 31) - 1, 0x80, 0xFF80, 0x8000]
    init = {i: r.choice(special) if r.random() < .25 else r.getrandbits(32) for i in range(1, 27)}; init.update({27: data + 0x100, 28: data + 0x300, 29: 0, 30: 0, 31: r.getrandbits(32)})
    x = lambda: r.randrange(32); rd = lambda: 0 if r.random() < .06 else r.randrange(1, 27); blocks = []; count = 0
    def plain():
        p = r.random()
        if p < .34: d, a, b = rd(), x(), x(); return f"{r.choice(ALU_R)} x{r.choice([d, d, a if a < 27 else d])},x{a},x{b}"
        if p < .54: return f"{r.choice(ALU_I)} x{rd()},x{x()},{r.randrange(-2048, 2048)}"
        if p < .62: return f"{r.choice(SH)} x{rd()},x{x()},{r.randrange(32)}"
        if p < .70: return f"{r.choice(['lui', 'auipc'])} x{rd()},0x{r.getrandbits(20):x}"
        o = r.choice(list(SIZE)); i = r.randrange(-256, 252); i -= i % SIZE[o]; return f"{o} x{x() if o in ('sb', 'sh', 'sw') else rd()},{i}(x{r.choice((27, 28))})"
    while count < n:
        p = r.random()
        if p < .06: body = [plain() for _ in range(r.randrange(1, 4))]; b = [f"addi x29,x0,{r.randrange(2, 5)}", *body, "addi x29,x29,-1", f"bne x29,x0,.-{4 * (len(body) + 1)}"]
        elif p < .20: b = [("branch", r.choice(BR), x(), x())]
        elif p < .25: b = [("jal", rd())]
        elif p < .30: b = [("jalr", rd(), r.randrange(2))]
        else: b = [plain()]
        blocks.append(b); count += len(b)
    start = [0]
    for b in blocks: start.append(start[-1] + 4 * len(b))
    src = []
    for i, b in enumerate(blocks):
        t = start[min(len(blocks), i + r.randrange(1, 5))]; h = b[0]
        src += b if isinstance(h, str) else [f"{h[1]} x{h[2]},x{h[3]},.+{t - start[i]}"] if h[0] == "branch" else [f"jal x{h[1]},.+{t - start[i]}"] if h[0] == "jal" else [f"jalr x{h[1]},{t + h[2]}(x30)"]
    return src + ["ecall"], init

def directed():
    """name -> (source, initial registers, initial memory, extra rows after a stop, terminal PC)"""
    t = lambda s: max(assemble(s)) + 4; D = {"A": (A, {}, {}, 0, t(A)), "B": (B, {}, {}, 0, t(B)), "C": (C, {6: 0x66}, {}, 0, t(C))}
    D["utility"] = (UTILITY, {10: 0x2000, 11: 0x2004}, {0x2000: 230}, 0, t(UTILITY)); D["reset"] = (RESET, {1: 10}, {}, 0, t(RESET))
    D["boundary"] = (BOUNDARY, {1: 1, 4: 31, 5: 100, 6: 23, 8: 1 << 31, 9: (1 << 31) - 1, 20: 0x80}, {}, 0, t(BOUNDARY))
    for n, (s, _) in STOPS.items(): D[n] = (s, {3: 0x33, 1: 5, 2: 7}, SENTINEL, 2, None)
    return D
def execute(src, regs, mem, extra, term, pc=0): return run(assemble(src), 400, State(pc, regs, mem), extra, term)
