"""Programs of Chapter 15. Each entry: (image, registers, memory, start PC, oracle rows, fetch slots, final state). Dependent instructions follow each other without empty slots."""
from hazard_pipe import *
import programs14 as P14
from programs import FIVE_SEEDS, SEED
R1 = {1: 5, 2: 10, 3: 7, 4: 3, 5: 100, 10: 0x80, 11: 0xA1B2C3D4, 12: 0x11223344, 14: 0x99AABBCC, 20: 100, 21: 7, 22: 0x80000000, 27: 0x100, 28: 0x300}
MEM0 = P14.MEM0
GOLDEN = "add x5,x2,x3\nsub x6,x5,x4"
PRIORITY = "addi x5,x0,1\naddi x5,x0,2\nadd x6,x5,x0"
ISA = {
    "ISA15-001": "add x5,x2,x3\nsub x6,x5,x4\nxor x7,x6,x5\nadd x8,x7,x6",
    "ISA15-002": "addi x5,x0,1\naddi x5,x5,2\nadd x6,x5,x5\nadd x7,x5,x6",
    "ISA15-003": "lw x5,0(x10)\naddi x6,x5,1\nadd x7,x5,x6",
    "ISA15-004": "add x5,x2,x3\nsw x5,0(x10)\naddi x9,x10,4\nsh x5,0(x9)\nsb x5,2(x9)\nlw x7,0(x9)\nlw x6,0(x10)",
    "ISA15-005": "addi x5,x0,0\nbne x5,x0,.+8\nbeq x5,x0,.+8\naddi x6,x0,6\naddi x7,x0,7"}
HAND = {"GOLDEN": [0x003102B3, 0x40428333], "PRIORITY": [0x00100293, 0x00200293, 0x00028333], "ISA15-001": [0x003102B3, 0x40428333, 0x005343B3, 0x00638433], "ISA15-002": [0x00100293, 0x00228293, 0x00528333, 0x006283B3],
        "ISA15-003": [0x00052283, 0x00128313, 0x006283B3], "ISA15-004": [0x003102B3, 0x00552023, 0x00450493, 0x00549023, 0x00548123, 0x0004A383, 0x00052303], "ISA15-005": [0x00000293, 0x00029463, 0x00028463, 0x00600313, 0x00700393]}
OUTSIDE = {  # control hazards: Chapter 16. name: source, number of fetch slots
    "taken_branch": ("addi x5,x0,0\nbeq x5,x0,.+16\naddi x6,x0,1\naddi x7,x0,2\naddi x8,x0,3\naddi x9,x0,4", 8), "after_ecall": ("ecall\naddi x6,x0,1", 2)}
def make(src, regs=R1, mem=MEM0, pc=0, extra=0, gap=lambda: 0, steps=400, slots=None):
    im = assemble(src); s, rows = run(im, steps, State(pc, regs, mem), extra, max(im) + 4); return im, regs, mem, pc, rows, slots or flow_slots(rows, gap), s
FILL = ["add x15,x20,x21", "xor x16,x20,x21", "ori x17,x20,1", "sub x18,x22,x20"]
PRODUCERS = {"add": "add x5,x2,x23", "addi": "addi x5,x2,134", "lui": "lui x5,0", "auipc": "auipc x5,0", "jal": "jal x5,.+4", "jalr": "jalr x5,8(x0)", "lw": "lw x5,0(x10)", "lh": "lh x5,4(x10)", "lhu": "lhu x5,6(x10)", "lb": "lb x5,8(x10)", "lbu": "lbu x5,9(x10)"}
CONSUMERS = {"rs1": "sub x6,x5,x20", "rs2": "sub x6,x20,x5", "imm": "xori x6,x5,-1", "load_addr": "lw x6,0(x5)", "store_addr": "sw x11,4(x5)", "sw_data": "sw x5,64(x10)", "sh_data": "sh x5,66(x10)", "sb_data": "sb x5,65(x10)", "branch_rs1": "beq x5,x24,.+8", "branch_rs2": "bne x24,x5,.+8", "jalr_rs1": None}
MEMX = {0x80: 0x140, 0x84: 0x148014C, 0x88: 0x4844, **{a: 0x01010101 * (a // 4 % 200 + 17) for a in [*range(0, 0x80, 4), *range(0x140, 0x150, 4), 0x200, 0x204]}}
def matrix():
    """Every producer class x every reader x distance 1 to 4. The reader result differs for the old value of x5 (200)."""
    t = {}
    for p, a in PRODUCERS.items():
        g = {**R1, 5: 0x200, 23: 0x136}; s, _ = run(assemble([FILL[0], a]), 2, State(0, g, MEMX), 0, 8); v = s.x[5]; g[24] = v
        for c, b in CONSUMERS.items():
            for d in (1, 2, 3, 4):
                at = 4 * (d + 1); L = [FILL[0], a, *FILL[1:d], b or f"jalr x6,{at + 4 - v}(x5)", "addi x19,x20,1", "addi x25,x20,2"]; t[f"{p}_{c}_{d}"] = make(L, g, MEMX)
    return t
def dependent_program(seed, n=None):
    """Random program with few registers, so most sources have a producer 1 to 3 instructions earlier. Pointers are also calculated or loaded. Branches go both ways."""
    r = random.Random(seed); n = n or r.randrange(15, 45); D = [1, 2, 3, 4, 5]; init = {i: r.choice((0, 1, M - 1, 1 << 31, 0x7FFFFFFF)) if r.random() < .3 else r.getrandbits(32) for i in range(1, 32)}; init.update({27: 0x100, 28: 0x300, 8: 0x120, 9: 0x310})
    mem = {4 * i: r.choice((0x100, 0x300)) + 4 * r.randrange(16) for i in range(8)}; s = State(0, init, mem); L = []; by = lambda *c: [k for k, v in CLASS.items() if v in c]; sh = ["slli", "srli", "srai"]
    while len(L) < n:
        k = r.choice(("OP", "OP", "OP-IMM", "OP-IMM", "LUI", "AUIPC", "LOAD", "LOAD", "LOAD", "STORE", "STORE", "BRANCH", "JAL", "PTR", "LPTR")); a, b = (r.choice([0, *D, *D]) for _ in "ab"); rd = 0 if r.random() < .06 else r.choice(D); skip = False
        if k == "OP": t = f"{r.choice(by('OP'))} x{rd},x{a},x{b}"
        elif k == "OP-IMM": m = r.choice(by("OP-IMM")); t = f"{m} x{rd},x{a},{r.randrange(32) if m in sh else r.randrange(-2048, 2048)}"
        elif k in ("LUI", "AUIPC"): t = f"{k.lower()} x{rd},0x{r.getrandbits(20):x}"
        elif k == "JAL": t = f"jal x{rd},.+4"
        elif k == "PTR": t = f"addi x{r.choice((8, 9))},x{r.choice((27, 28))},{4 * r.randrange(16)}"
        elif k == "LPTR": t = f"lw x{r.choice((8, 9))},{4 * r.randrange(8)}(x0)"
        elif k == "BRANCH": m = r.choice(list(TAKEN)); skip = TAKEN[m](s.x[a], s.x[b]); t = f"{m} x{a},x{b},.+8"
        else: m = r.choice(by(k)); o = r.randrange(0, 64); o -= o % SIZE[m]; t = f"{m} x{b if k == 'STORE' else rd},{o}(x{r.choice((8, 9, 8, 9, 27))})"
        q = step(s, list(assemble(t).values())[0]); assert q["status"] == "supported", t; L.append(t)
        if skip: L.append("addi x1,x0,-1")                    # never executed
    return L, init, mem
def inside():
    """Every program obeys the profile of Chapter 15. suite -> name -> entry"""
    lim = {"x0_alu": "addi x0,x20,5\nadd x6,x0,x5", "x0_load": "lw x0,0(x10)\nadd x6,x0,x5", "x0_store": "addi x0,x20,5\nsw x0,0(x10)", "unused_rs2": "lw x4,0(x10)\naddi x6,x2,4", "unused_lui": "lw x5,0(x10)\nlui x6,0x28", "unused_jal": "lw x4,0(x10)\njal x6,.+4\nadd x7,x6,x4",
           "both": "add x5,x2,x3\nadd x6,x5,x5", "both_load": "lw x5,0(x10)\nadd x6,x5,x5", "two_sources": "add x5,x2,x3\nsub x7,x20,x21\nadd x6,x5,x7", "load_then_alu_source": "lw x5,0(x10)\nsub x7,x20,x21\nadd x6,x5,x7", "self": "addi x5,x5,1\naddi x5,x5,1\naddi x5,x5,1\naddi x5,x5,1", "chain_load": "lw x5,0(x0)\nlw x5,0(x5)\nlw x5,0(x5)\naddi x5,x5,1",
           "alu_alu": "addi x5,x0,1\naddi x5,x0,2\nadd x6,x5,x0", "alu_load": "addi x5,x0,1\nlw x5,0(x10)\nadd x6,x5,x0", "load_alu": "lw x5,0(x10)\naddi x5,x0,2\nadd x6,x5,x0", "load_load": "lw x5,0(x10)\nlw x5,4(x10)\nadd x6,x0,x5", "three_writers": "addi x5,x0,1\naddi x5,x0,2\naddi x5,x0,3\nadd x6,x5,x5", "branch_load": "lw x5,0(x10)\nbeq x5,x0,.+8\nbne x0,x5,.+8\naddi x6,x0,1\naddi x7,x0,2"}
    B = {k: make(v, mem={0: 4, 4: 8, 8: 0x50, **MEM0}) for k, v in lim.items()}
    B |= {"misaligned_forwarded": make("addi x5,x0,0x82\nlw x6,0(x5)", extra=1), "target_forwarded": make("addi x5,x0,6\njalr x1,0(x5)", extra=1), "illegal_no_reader": make("lw x5,0(x10)\n.word 0x0252C2B3", extra=1), "ecall_after_load": make("lw x5,0(x10)\necall", extra=1)}
    B |= {f"idle_{k}": make(PRIORITY, slots=s) for k, s in (("1_0", [0, 2, 3]), ("0_1", [0, 1, 3]), ("0_2", [0, 1, 4]), ("2_2", [0, 3, 6]))}; B["idle_in_stall"] = make("lw x5,0(x10)\naddi x6,x5,1\nadd x7,x6,x5", slots=[0, 1, 3]); B["empty_x31"] = make("addi x2,x0,1\nadd x6,x31,x0\nadd x7,x31,x6", slots=[0, 2, 3])
    st = {f"{a}{i}_{b}{j}_{d}": make([f"{a} x11,{i}(x10)", *["add x15,x20,x21"] * (d - 1), f"{b} x6,{j}(x10)", "addi x7,x6,1"]) for a in ("sb", "sh", "sw") for i in range(0, 4, SIZE[a]) for b in ("lb", "lbu", "lh", "lhu", "lw") for j in range(0, 4, SIZE[b]) for d in (1, 2)}
    st |= {"other_word": make("sw x11,0(x10)\nlw x6,4(x10)"), "two_stores": make("sw x11,0(x10)\nsb x12,1(x10)\nlw x6,0(x10)"), "pointer_store_load": make("addi x9,x10,4\nsw x9,0(x10)\nlw x8,0(x10)\nsw x8,0(x8)\nlw x6,0(x8)")}
    S = {"golden": {"golden": make(GOLDEN), "priority": make(PRIORITY)}, "matrix": matrix(), "boundary": B, "store": st, "isa": {n: make(s) for n, s in ISA.items()}}
    S["campaign"] = {"golden": S["golden"]["golden"], "priority": S["golden"]["priority"], "load_use": make(ISA["ISA15-003"]), "x0": B["x0_alu"], "unused": B["unused_rs2"], "empty": B["empty_x31"], "store": S["isa"]["ISA15-004"], "distance_3": make("add x5,x2,x3\nadd x15,x20,x21\nxor x16,x20,x21\nsub x6,x5,x4")}
    r = random.Random(SEED + 15); d = lambda s, gap=lambda: 0: (lambda L, g, m: make(L, g, m, gap=gap))(*dependent_program(s)); S["dense"] = {f"dense_{s}": d(SEED + s) for s in range(400)}; S["dense_idle"] = {f"idle_{s}": d(SEED + 1000 + s, lambda: r.choice((0, 0, 0, 1, 2, 5))) for s in range(150)}
    o = P14.inside(); re = lambda e: (*e[:5], flow_slots(e[4]), e[6]); S["old14"] = {f"{k}_{n}": re(e) for k in ("golden", "directed", "boundary", "isa", "old", "seeds", "free") for n, e in o[k].items()}; S["bulk"] = {n: re(e) for n, e in o["bulk"].items()}; S["old_far"] = {n: re(e) for n, e in o["old_far"].items()}; return S
def outside():
    """Control hazards. Rows are the predicted behavior of this core, not correct results."""
    t = {}
    for n, (src, k) in OUTSIDE.items():
        im = assemble(src); p = HazardPipe(im, State(0, R1, MEM0)); log = p.run([True] * k); t[n] = (im, R1, MEM0, 0, [dict(q, decoded=decode(q["instruction"])) for _, q, _ in log if q], [([x["n"] for x in L], g) for L, _, g in log], p.s)
    return t
