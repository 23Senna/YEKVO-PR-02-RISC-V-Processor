"""Programs of Chapter 17. Each entry as in make17. All programs of Chapters 11 and 14 to 16 without a rule for empty slots are used again."""
from core_pipe import *
GOLDEN17 = "addi x2,x0,10\naddi x3,x0,7\nadd x5,x2,x3\nsub x6,x5,x3\nbeq x6,x2,.+12\naddi x7,x0,99\naddi x8,x0,88\naddi x7,x0,12\nsw x7,0(x0)"
HAND17 = [0x00A00113, 0x00700193, 0x003102B3, 0x40328333, 0x00230663, 0x06300393, 0x05800413, 0x00C00393, 0x00702023]
DIRECTED = {"reset_first_commit": "addi x1,x0,1", "independent": "addi x1,x0,1\naddi x2,x0,2\naddi x3,x0,3\naddi x4,x0,4\naddi x5,x0,5", "from_ex_mem": "addi x5,x0,17\nsub x6,x5,x2", "from_mem_wb": "addi x5,x0,17\naddi x9,x0,1\nsub x6,x5,x2", "from_wb": "addi x5,x0,17\naddi x9,x0,1\naddi x15,x0,2\nsub x6,x5,x2",
    "load_use": "lw x5,0(x10)\naddi x6,x5,1\nadd x7,x5,x6", "taken": "beq x2,x2,.+12\naddi x6,x0,99\nsw x11,0(x10)\naddi x7,x0,7", "not_taken": "bne x2,x2,.+12\naddi x6,x0,99\nsw x11,0(x10)\naddi x7,x0,7", "branch_after_alu": "addi x5,x0,0\nbeq x5,x0,.+12\naddi x6,x0,99\nsw x11,0(x10)\naddi x7,x0,7",
    "branch_after_load": "lw x5,16(x10)\nbeq x5,x0,.+12\naddi x6,x0,99\nsw x11,0(x10)\naddi x7,x0,7", "store": "addi x5,x0,-86\naddi x9,x10,4\nsw x5,0(x9)\nsh x5,6(x9)\nsb x5,9(x9)\nlw x6,8(x9)", "load": "lw x5,0(x10)\nlh x6,2(x10)\nlbu x7,1(x10)\nlb x8,3(x10)\nlhu x9,4(x10)", "x0": "addi x0,x0,5\nadd x6,x0,x0\nlw x0,0(x10)\nadd x7,x0,x0\njal x0,.+8\naddi x8,x0,1\nsw x0,0(x10)"}
CHAIN = "addi x5,x0,0xAB\naddi x9,x10,2\nsb x5,1(x9)\nsw x5,2(x9)\nlbu x6,1(x9)"                                     # RTL17-003: dependent stores with neighbouring byte enables
MIX = "addi x1,x0,1\naddi x2,x0,2\nlw x3,0(x10)\nadd x4,x3,x2\njal x5,.+8\naddi x6,x0,99\nlui x7,0x12345\nauipc x8,0x1"      # RTL17-004: neighbours with different rd and value
def suites17():
    O = suites16(); mk = lambda s, regs=R16, mem=MEM0: make17(*make16(s, regs, mem)[:5]); re = lambda e: make17(*e[:5]); S = {"golden": {"golden": mk(GOLDEN17, {}, {})}, "directed": {n: mk(s) for n, s in DIRECTED.items()}, "chain": {"store_chain": mk(CHAIN), "commit_mix": mk(MIX)}}
    for k in ("isa", "owners", "boundary", "flow", "old15", "old_store", "dense", "old14", "bulk", "old_far", "cases"): S[k] = {n: re(e) for n, e in O[k].items() if not n.startswith("gap_")}
    S["mixed"] = {f"mixed_{s}": (lambda L, i, m: make17(*make16("\n".join(L), i, m)[:5]))(*flow_program(SEED + 3600 + s)) for s in range(200)}; C = O["campaign"]
    S["campaign"] = {"golden": S["golden"]["golden"], "store_chain": S["chain"]["store_chain"], "commit_mix": S["chain"]["commit_mix"], "wrong_store": re(C["store"]), "stop_wait": re(C["stop_wait"]), "load_use": S["directed"]["load_use"]}; return S
