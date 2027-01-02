"""Programs of Chapter 16. Each entry: (image, registers, memory, start PC, oracle rows, gaps, final state). No distance rule remains: wrong-path instructions are really fetched."""
from control_pipe import *
R16 = {**R1, 6: 0x666, 7: 0x777, 8: 0x888, 9: 0x8C, 13: 0x55667788}
GOLDEN16 = "beq x0,x0,.+12\naddi x6,x0,99\naddi x8,x0,88\naddi x7,x0,7"
ISA16 = {
    "ISA16-001": GOLDEN16,
    "ISA16-002": "bne x0,x0,.+12\naddi x6,x0,99\naddi x8,x0,88\naddi x7,x0,7",
    "ISA16-003": "beq x0,x0,.+12\nsw x11,0(x10)\nsb x12,5(x10)\nlw x6,0(x10)",
    "ISA16-004": "jal x1,.+12\naddi x6,x0,99\naddi x8,x0,88\naddi x7,x1,3",
    "ISA16-005a": "addi x5,x0,0\nbeq x5,x0,.+12\naddi x6,x0,99\naddi x8,x0,88\naddi x7,x0,7",
    "ISA16-005b": "lw x5,16(x10)\nbeq x5,x0,.+12\naddi x6,x0,99\naddi x8,x0,88\naddi x7,x0,7"}
HAND16 = {"ISA16-001": [0x00000663, 0x06300313, 0x05800413, 0x00700393], "ISA16-002": [0x00001663, 0x06300313, 0x05800413, 0x00700393], "ISA16-003": [0x00000663, 0x00B52023, 0x00C502A3, 0x00052303], "ISA16-004": [0x00C000EF, 0x06300313, 0x05800413, 0x00308393],
          "ISA16-005a": [0x00000293, 0x00028663, 0x06300313, 0x05800413, 0x00700393], "ISA16-005b": [0x01052283, 0x00028663, 0x06300313, 0x05800413, 0x00700393]}
def make16(src, regs=R16, mem=MEM0, pc=0, extra=0, gaps=(0,), steps=600, end=None):
    im = assemble(src) if isinstance(src, str) else src; s, rows = run(im, steps, State(pc, regs, mem), extra, end or max(im) + 4); return im, regs, mem, pc, rows, tuple(gaps), s
OWNERS = {"beq_t": "beq x2,x2,.+{}", "bne_t": "bne x2,x3,.+{}", "blt_t": "blt x22,x2,.+{}", "bge_t": "bge x2,x22,.+{}", "bltu_t": "bltu x2,x22,.+{}", "bgeu_t": "bgeu x22,x2,.+{}", "jal_t": "jal x1,.+{}", "jalr_t": "jalr x1,{}(x0)",
          "beq_n": "beq x2,x3,.+{}", "bne_n": "bne x2,x2,.+{}", "blt_n": "blt x2,x22,.+{}", "bge_n": "bge x22,x2,.+{}", "bltu_n": "bltu x22,x2,.+{}", "bgeu_n": "bgeu x2,x22,.+{}"}
YOUNGER = {"rf": ["addi x6,x0,99", "addi x8,x0,88"], "store": ["sw x11,0(x10)", "sb x12,5(x10)"], "store_rf": ["sh x11,2(x10)", "addi x8,x0,88"], "load": ["lw x6,0(x10)", "lw x8,4(x10)"], "load_use": ["lw x6,0(x10)", "add x8,x6,x6"], "branch": ["beq x0,x0,.+20", "jal x6,.+16"], "jalr": ["jalr x6,0(x0)", "addi x8,x0,88"], "x0": ["addi x0,x0,1", "lui x6,0x12345"]}
STOP = {"illegal": ".word 0x0252C2B3", "ecall": "ecall", "zero": ".word 0x00000000", "load": "lw x6,1(x10)", "store": "sh x11,1(x10)", "target": "jalr x1,2(x0)"}
def owners():
    """Every control transfer, taken and not taken, in front of every kind of younger instruction. The target is 3 instructions away."""
    t = {}
    for o, a in OWNERS.items():
        for y, b in YOUNGER.items():
            if o[-1] == "n" and y in ("branch", "jalr"): b = ["bne x0,x0,.+16", "addi x8,x0,88"]
            at = 4; off = 12 if not o.startswith("jalr") else at + 12; t[f"{o}_{y}"] = make16("\n".join(["add x15,x20,x21", a.format(off), *b, "addi x7,x6,7", "add x9,x8,x7"]))
    return t
def boundary16():
    B = {"target_next": make16("beq x0,x0,.+4\naddi x6,x0,1\naddi x7,x6,1"), "target_two": make16("beq x0,x0,.+8\naddi x6,x0,1\naddi x7,x6,1"), "jal_next": make16("jal x1,.+4\naddi x6,x1,1\naddi x7,x6,1"), "chain": make16("jal x1,.+8\naddi x6,x0,1\njal x5,.+8\naddi x7,x0,1\nbeq x0,x0,.+8\naddi x8,x0,1\nadd x9,x1,x5"),
         "loop": make16("addi x5,x0,4\naddi x6,x6,1\nsw x6,0(x10)\naddi x5,x5,-1\nbne x5,x0,.-12\nlw x7,0(x10)"), "call": make16("jal x1,.+12\naddi x7,x6,1\njal x0,.+16\naddi x6,x0,5\njalr x0,0(x1)\naddi x8,x0,99\nadd x9,x6,x7"), "back_jal": make16("jal x0,.+12\naddi x6,x0,1\njal x0,.+8\njal x5,.-8\naddi x7,x6,1"),
         "self_target": make16("addi x5,x0,8\njalr x1,0(x5)\naddi x6,x1,0"), "branch_then_branch": make16("bne x2,x2,.+16\nbeq x2,x2,.+12\naddi x6,x0,1\naddi x8,x0,1\naddi x7,x0,7"), "not_taken_five": make16("\n".join(["bne x2,x2,.+40"] * 5 + ["addi x7,x0,7"])),
         "jalr_from_load": make16("lw x5,16(x10)\njalr x1,20(x5)\naddi x6,x0,1\naddi x8,x0,1\naddi x7,x0,7\nadd x9,x1,x7"), "two_old_writers": make16("addi x5,x0,1\naddi x5,x0,0\nbeq x5,x0,.+12\naddi x6,x0,1\naddi x8,x0,1\naddi x7,x0,7"), "older_store": make16("sw x11,0(x10)\nbeq x0,x0,.+12\nsw x12,0(x10)\nsw x12,4(x10)\nlw x7,0(x10)"),
         "older_load": make16("lw x5,0(x10)\njal x1,.+12\naddi x5,x0,1\naddi x1,x0,1\nadd x7,x5,x1"), "branch_waits": make16("lw x5,0(x10)\nbne x5,x0,.+12\nlw x6,0(x10)\nadd x8,x6,x6\naddi x7,x0,7"), "wrong_then_same": make16("addi x5,x0,1\nbeq x0,x0,.+12\naddi x5,x0,2\naddi x5,x0,3\nadd x7,x5,x5")}
    for n, w in STOP.items():
        for m, y in (("rf", "addi x6,x0,99\naddi x8,x0,88\naddi x7,x0,77"), ("store", "sw x11,0(x10)\nsw x12,4(x10)\nsw x12,8(x10)"), ("wait", "lw x5,0(x10)\nadd x6,x5,x5\naddi x8,x0,1"), ("jump", "jal x6,.+12\naddi x8,x0,1\naddi x7,x0,1\naddi x9,x0,1"), ("stop", "ecall\necall\necall")): B[f"stop_{n}_{m}"] = make16(f"addi x15,x0,3\n{w}\n{y}", extra=2)
    B["stop_after_branch"] = make16("beq x0,x0,.+12\necall\n.word 0\naddi x7,x0,7"); B["stop_at_target"] = make16("jal x1,.+12\naddi x6,x0,1\naddi x8,x0,1\necall\naddi x7,x0,1", extra=2); B["far_start"] = make16(assemble(".org 0x100\njal x1,.-256") | assemble("addi x6,x1,0\njalr x0,8(x0)\naddi x7,x0,7"), pc=0x100, end=12)
    for g in ((0, 1), (1, 0), (0, 2), (0, 0, 1), (0, 3), (2, 1, 0)):
        for n, s in (("taken", GOLDEN16), ("wait", ISA16["ISA16-005b"]), ("loop", "addi x5,x0,3\naddi x5,x5,-1\nbne x5,x0,.-4\naddi x7,x0,7")): B[f"gap_{n}_{''.join(map(str, g))}"] = make16(s, gaps=g)
        B[f"gap_stop_{''.join(map(str, g))}"] = make16("lw x5,0(x10)\n.word 0\nlw x6,0(x10)\nadd x7,x6,x6", extra=1, gaps=g)
    return B
def flow_program(seed):
    """Random program with forward and backward branches, jumps, calculated targets and instructions of every kind behind them. About half of the branches are taken."""
    r = random.Random(seed); init = {i: r.choice((0, 1, M - 1, 1 << 31)) if r.random() < .4 else r.getrandbits(32) for i in range(1, 32)}; init.update({27: 0x100, 28: 0x300}); D = [1, 2, 3, 4, 5]; by = lambda *c: [k for k, v in CLASS.items() if v in c]; sh = ["slli", "srli", "srai"]
    def plain():
        k = r.choice(("OP", "OP-IMM", "OP-IMM", "LUI", "AUIPC", "LOAD", "LOAD", "STORE", "STORE")); a, b = (r.choice([0, *D, *D]) for _ in "ab"); rd = 0 if r.random() < .06 else r.choice(D)
        if k == "OP": return f"{r.choice(by('OP'))} x{rd},x{a},x{b}"
        if k == "OP-IMM": m = r.choice(by("OP-IMM")); return f"{m} x{rd},x{a},{r.randrange(32) if m in sh else r.randrange(-2048, 2048)}"
        if k in ("LUI", "AUIPC"): return f"{k.lower()} x{rd},0x{r.getrandbits(20):x}"
        m = r.choice(by(k)); o = r.randrange(0, 64); o -= o % SIZE[m]; return f"{m} x{b if k == 'STORE' else rd},{o}(x{r.choice((27, 28))})"
    L = []
    for _ in range(r.randrange(4, 12)):
        L += [plain() for _ in range(r.randrange(0, 4))]; k = r.random(); n = r.randrange(1, 5); a, b = r.choice([0, *D]), r.choice([0, *D]); junk = lambda: r.choice((".word 0x00000000", "ecall", "jal x5,.+8", "beq x0,x0,.+12", f"lw x6,{4 * r.randrange(8)}(x27)", f"sw x3,{4 * r.randrange(8)}(x28)", plain(), plain(), plain()))
        if k < .5: L += [f"{r.choice(list(TAKEN))} x{a},x{b},.+{4 * n + 4}"] + [plain() for _ in range(n)]                       # both paths are legal
        elif k < .65: L += [f"jal x{r.choice((0, 1, 5))},.+{4 * n + 4}"] + [junk() for _ in range(n)]
        elif k < .8: L += [f"jalr x{r.choice((0, 1, 5))},{4 * (len(L) + n + 1)}(x0)"] + [junk() for _ in range(n)]
        elif k < .9: c = r.choice((11, 12)); L += [f"addi x{c},x0,{r.randrange(1, 5)}"] + (body := [plain() for _ in range(n)]) + [f"addi x{c},x{c},-1", f"bne x{c},x0,.-{4 * (len(body) + 1)}"]
        else: L += [f"lw x5,{4 * r.randrange(8)}(x27)", f"{r.choice(list(TAKEN))} x5,x{b},.+{4 * n + 4}"] + [plain() for _ in range(n)]
    L.append("addi x7,x7,1"); return L, init, {0x100 + 4 * i: r.choice((0, 1, M - 1, r.getrandbits(32))) for i in range(32)}
def suites16():
    """suite -> name -> entry"""
    f = lambda s, g=(0,): (lambda L, i, m: make16("\n".join(L), i, m, gaps=g))(*flow_program(s)); r = random.Random(SEED + 16); O = inside(); re = lambda e: (*e[:5], (0,), e[6])
    S = {"golden": {"golden": make16(GOLDEN16)}, "isa": {n: make16(s) for n, s in ISA16.items()}, "owners": owners(), "boundary": boundary16(), "flow": {f"flow_{s}": f(SEED + 1600 + s) for s in range(400)}, "flow_gaps": {f"gaps_{s}": f(SEED + 2600 + s, tuple(r.choice((0, 0, 0, 1, 2, 3)) for _ in range(7))) for s in range(150)}}
    S["cases"] = {"normal": make16("addi x5,x0,1\naddi x6,x5,1\naddi x7,x6,1\naddi x8,x7,1"), "stall_only": make16("lw x5,0(x10)\naddi x6,x5,1\naddi x7,x6,1"), "redirect_only": make16(GOLDEN16), "stall_then_redirect": make16(ISA16["ISA16-005b"]), "stop_in_stall": make16("ecall\nlw x5,0(x10)\nadd x6,x5,x5\naddi x8,x0,1", extra=1)}
    S["campaign"] = {"golden": S["golden"]["golden"], "not_taken": S["isa"]["ISA16-002"], "store": S["isa"]["ISA16-003"], "jal": S["isa"]["ISA16-004"], "distance_4": make16("beq x0,x0,.+16\naddi x6,x0,99\naddi x8,x0,88\naddi x9,x0,77\naddi x7,x0,7"), "branch_wait": S["isa"]["ISA16-005b"], "wrong_branch": make16("addi x15,x0,3\nbeq x0,x0,.+12\nbeq x0,x0,.+12\naddi x8,x0,88\naddi x7,x0,7\naddi x9,x0,9"), "stop_wait": S["boundary"]["stop_illegal_wait"], "stop_jump": S["boundary"]["stop_ecall_jump"], "stop_rf": S["boundary"]["stop_ecall_rf"]}
    S["old15"] = {f"{k}_{n}": re(e) for k in ("golden", "boundary", "isa") for n, e in O[k].items()} | {n: re(e) for n, e in list(O["matrix"].items())}; S["old_store"] = {n: re(e) for n, e in O["store"].items()}; S["dense"] = {n: re(e) for n, e in O["dense"].items()}; S["old14"] = {n: re(e) for n, e in O["old14"].items()}; S["bulk"] = {n: re(e) for n, e in O["bulk"].items()}; S["old_far"] = {n: re(e) for n, e in O["old_far"].items()}
    return S
