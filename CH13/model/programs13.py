"""Programs of Chapter 13: the ISA13 exercises and the memory and target limits. All other programs come from Chapter 11."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH11/model"))
from programs import *
W1, W2 = 0x80FF7F01, 0x0000C0DE
ISA = {  # name: source, registers, memory, extra rows after a stop
    "ISA13-001": ("add x3,x1,x2", {1: 0x15, 2: 0x27}, {}, 0),
    "ISA13-002": ("lb x1,3(x10)\nlbu x2,3(x10)\nlh x3,2(x10)\nlhu x4,2(x10)\nlw x5,0(x10)\nlb x6,1(x10)\nlw x0,4(x10)", {10: 0x40}, {0x40: W1, 0x44: W2}, 0),
    "ISA13-003": ("sb x11,1(x10)\nsb x11,3(x10)\nsh x11,2(x10)\nsw x11,4(x10)\nsw x11,2(x10)", {10: 0x40, 11: 0xA1B2C3D4}, {}, 0),
    "ISA13-004": ("beq x1,x2,.+8\naddi x4,x0,1\nbne x1,x2,.+8\nbeq x1,x2,.+6", {1: 5, 2: 5}, {}, 0),
    "ISA13-005a": ("ecall", {3: 0x33}, {0x40: W1}, 1), "ISA13-005b": (".word 0x022081B3", {1: 5, 2: 7, 3: 0x33}, {0x40: W1}, 1)}
HAND = {"ISA13-001": [0x002081B3], "ISA13-002": [0x00350083, 0x00354103, 0x00251183, 0x00255203, 0x00052283, 0x00150303, 0x00452003], "ISA13-003": [0x00B500A3, 0x00B501A3, 0x00B51123, 0x00B52223, 0x00B52123],
        "ISA13-004": [0x00208463, 0x00100213, 0x00209463, 0x00208363], "ISA13-005a": [0x00000073], "ISA13-005b": [0x022081B3]}
LIMITS = """sw x1,0(x20)          # lowest word
addi x5,x0,1          # four cycles after five cycles
sw x2,0(x21)          # highest word
lw x3,0(x20)
add x4,x3,x3          # uses the loaded value at once
lb x6,3(x21)          # highest byte, sign 1
lbu x7,3(x21)
sb x5,3(x21)
lw x8,-4(x22)
lh x9,2(x21)          # halfword with sign 0
sh x1,0(x20)
lhu x10,0(x20)
beq x3,x3,.+4         # target = next instruction
bne x3,x3,.-8         # not taken, backward target
jal x11,.+4
auipc x12,0
jalr x13,9(x12)       # bit 0 is cleared, target = next instruction + 4
addi x14,x0,99        # skipped
lw x0,0(x21)
sw x0,0(x20)"""
def table():
    """name -> (image, registers, memory, oracle rows, final state)"""
    t = {}
    for n, (src, g, m, extra, term) in directed().items(): s, rows = execute(src, g, m, extra, term); t[n] = (assemble(src), g, m, rows, s)
    for n, (src, g, m, extra) in ISA.items(): im = assemble(src); s, rows = run(im, 50, State(0, g, m), extra, max(im) + 4); t[n] = (im, g, m, rows, s)
    im = assemble(LIMITS); g = {1: 0x1234ABCD, 2: 0x9ABCDEF0, 20: 0, 21: 0x3FC, 22: 0x400}; s, rows = run(im, 50, State(0, g), 0, max(im) + 4); t["limits"] = (im, g, {}, rows, s); return t
def random_case(seed): src, g = random_program(seed); im = assemble(src); s, rows = run(im, 1000, State(0, g)); return im, g, {}, rows, s
SUITES = dict(smoke=["A", "utility"], directed=["A", "B", "C"], boundary=["boundary", "reset", "limits"], stops=list(STOPS), isa=list(ISA), campaign=["A", "B", "C", "ecall", "illegal_funct7", "illegal_opcode", "misaligned_load", "misaligned_store", "misaligned_jal", "reset"])
