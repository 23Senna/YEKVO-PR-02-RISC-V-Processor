"""Programs of Chapter 14. Each entry becomes (image, registers, memory, start PC, oracle rows, fetch slots, final state)."""
from pipe_model import *
from programs import A, B, C, BOUNDARY, FIVE_SEEDS, SEED, STOPS, directed, execute, random_program
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH13/model"))
from programs13 import LIMITS, ISA as ISA13, W1, W2, random_case, table as table13
R0 = {1: 5, 2: 10, 3: 0x33, 6: 0xF0F0F0F0, 7: 0x0FF00FF0, 10: 0x80, 11: 0xA1B2C3D4, 12: 0x11223344, 13: 0x55667788, 14: 0x99AABBCC, 20: 100, 21: 7, 22: 0x80000000, 23: 0x12345678, 24: 0x0F0F00FF}
MEM0 = {0x80: 0x80FF7F01, 0x84: 0x9ABC80DE}
GOLDEN = ".org 0x1000\naddi x5,x2,7\nxor x9,x6,x7\nori x12,x10,3"
ISA = {
    "ISA14-001": "addi x1,x0,11\nadd x2,x20,x21\nsub x3,x22,x23\nxori x4,x24,-1\nslli x5,x20,4\nsltu x6,x21,x22\nlui x7,0x12345\nand x8,x23,x24\nor x9,x20,x24\nauipc x10,0x1",
    "ISA14-002": "lw x1,0(x10)\naddi x2,x20,1\nlb x3,5(x10)\nxor x4,x20,x21\nlhu x5,6(x10)\nadd x6,x1,x20\nsub x7,x3,x21\nlw x0,0(x10)\nadd x8,x5,x20",
    "ISA14-003": "sb x11,0(x10)\nsb x12,1(x10)\nsb x13,6(x10)\nsh x14,8(x10)\nsh x11,14(x10)\nsw x12,16(x10)\nsw x13,-4(x10)"}
OUTSIDE = {  # name: source, number of fetch slots
    "ISA14-004": ("add x3,x1,x2\nadd x4,x3,x3", 2), "load_use": ("lw x3,0(x10)\naddi x4,x3,1", 2), "store_load": ("sw x11,0(x10)\nlw x4,0(x10)", 2),
    "ISA14-005": ("beq x2,x2,.+24\naddi x3,x0,1\naddi x4,x0,2\naddi x5,x0,3\naddi x6,x0,4\naddi x7,x0,5\naddi x8,x0,6", 6), "after_ecall": ("ecall\naddi x3,x0,1", 2)}
HAND = {"GOLDEN": [0x00710293, 0x007344B3, 0x00356613],
        "ISA14-001": [0x00B00093, 0x015A0133, 0x417B01B3, 0xFFFC4213, 0x004A1293, 0x016AB333, 0x123453B7, 0x018BF433, 0x018A64B3, 0x00001517],
        "ISA14-002": [0x00052083, 0x001A0113, 0x00550183, 0x015A4233, 0x00655283, 0x01408333, 0x415183B3, 0x00052003, 0x01428433],
        "ISA14-003": [0x00B50023, 0x00C500A3, 0x00D50323, 0x00E51423, 0x00B51723, 0x00C52823, 0xFED52E23], "ISA14-004": [0x002081B3, 0x00318233], "ISA14-005": [0x00210C63, 0x00100193, 0x00200213, 0x00300293, 0x00400313, 0x00500393, 0x00600413]}
FILL = ["addi x1,x0,1", "add x2,x20,x21", "xor x3,x20,x21", "lui x4,0x5", "sub x5,x22,x20", "or x6,x20,x21", "andi x7,x24,15", "slli x8,x21,3"]
STATUS_CASES = {"ecall": "ecall", "illegal": ".word 0x022081B3", "misaligned_load": "lw x3,2(x10)", "misaligned_store": "sh x11,1(x10)", "misaligned_jal": "jal x3,.+6", "misaligned_branch": "beq x0,x0,.+6"}
def make(src, regs=R0, mem=MEM0, pc=0, extra=0, slots=None, gap=lambda: 0, steps=400):
    im = assemble(src); s, rows = run(im, steps, State(pc, regs, mem), extra, max(im) + 4); return im, regs, mem, pc, rows, slots or issue(rows, gap), s
def inside():
    """Every program obeys the profile. suite -> name -> entry"""
    S = {"golden": {"golden": make(GOLDEN, pc=0x1000)}}
    S["directed"] = {"single_add": make("add x1,x20,x21"), "two": make(FILL[:2]), "three_alu": make(FILL[:3]), "load_then_alu": make("lw x1,0(x10)\nadd x2,x20,x21"), "store": make("sw x11,0(x10)"), "branch_not_taken": make("beq x20,x21,.+8\nadd x2,x20,x21"), "ten": make(ISA["ISA14-001"])}
    b = {f"length_{n}": make(FILL[:n]) for n in range(1, 9)}
    b |= {f"idle_{k}": make(FILL, slots=[i * (k + 1) for i in range(8)]) for k in (1, 2, 4)}; b["idle_mixed"] = make(FILL, slots=[0, 1, 3, 4, 8, 9, 10, 16])
    b |= {"status_" + k: make([*FILL[:3], v], extra=1) for k, v in STATUS_CASES.items()}
    b |= {"x0": make("addi x0,x20,5\nlw x0,0(x10)\nadd x1,x0,x0\njal x0,.+4"), "limit_raw": make(["add x9,x20,x21", *FILL[:3], "add x10,x9,x9"]), "limit_mem": make("sw x11,0(x10)\nadd x2,x20,x21\nlw x3,0(x10)"), "limit_flow": make("jal x1,.+12\naddi x3,x0,1\naddi x3,x0,2\nadd x2,x20,x21")}; S["boundary"] = b
    S["isa"] = {n: make(s) for n, s in ISA.items()}; r = random.Random(SEED)
    S["campaign"] = {"golden": S["golden"]["golden"], "stores": make("sb x11,0(x10)\nsb x12,1(x10)\nsw x13,4(x10)\nadd x1,x20,x21"), "mixed": make("add x1,x20,x21\nsw x11,0(x10)\nlw x2,4(x10)\nbeq x20,x21,.+8\nsub x3,x20,x21"), "idle": b["idle_2"], "jal_misaligned": b["status_misaligned_jal"]}
    T = table13(); old = lambda names: {n: (im, g, m, 0, q, issue(q), s) for n in names for im, g, m, q, s in [T[n]]}
    S["old"] = old(["A", "B", "C", "boundary", "reset", "limits", *STOPS]); S["old_far"] = old(["utility"])
    rc = lambda s: (lambda im, g, m, q, st: (im, g, m, 0, q, issue(q), st))(*random_case(s))
    S["seeds"] = {f"seed_{s}": rc(s) for s in FIVE_SEEDS}; S["bulk"] = {f"seed_{SEED + i}": rc(SEED + i) for i in range(400)}
    free = lambda s, gap=lambda: 0: (lambda L, g: make(L, g, {}, gap=gap))(*hazard_free_program(s))
    S["free"] = {f"free_{s}": free(SEED + s) for s in range(200)}; S["free_idle"] = {f"idle_{s}": free(SEED + 1000 + s, lambda: r.choice((0, 0, 0, 1, 2, 5))) for s in range(100)}; return S
def outside():
    """Programs that break the profile on purpose. Rows here are the predicted behavior of the pipeline, not correct results."""
    t = {}
    for n, (src, k) in OUTSIDE.items():
        im = assemble(src); p = Pipe(im, State(0, R0, MEM0)); log = p.run([True] * k); occ = [[x["n"] for x in L] for L, _ in log]; rows = [dict(q, decoded=decode(q["instruction"])) for _, q in log if q]; t[n] = (im, R0, MEM0, 0, rows, occ, p.s)
    return t
