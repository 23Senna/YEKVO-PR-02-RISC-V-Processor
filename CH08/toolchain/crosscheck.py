#!/usr/bin/env python3
"""Compare hand-predicted words with the GNU assembler, and the route oracle with register writes and PCs from Spike.
crosscheck.py        words and a random non-memory program
crosscheck.py show   print the ISA8 examples"""
import random, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "model"), str(Path(__file__).resolve().parents[2] / "common/scripts")]
from datapath_oracle import *
from spike import *
HAND = [("add x7,x5,x12", 0x00C283B3), ("addi x7,x5,12", 0x00C28393), ("lui x10,0x12345", 0x12345537), ("auipc x10,0x12345", 0x12345517), ("jal x1,.+32", 0x020000EF), ("beq x5,x12,.+16", 0x00C28863), ("lw x10,12(x5)", 0x00C2A503), ("sw x12,16(x5)", 0x00C2A823)]
OPNAME = {FAMILY[k]: k for k in ROUTE}
def replay(C, show=False):
    """Drive the class controls into the oracle and compare rd and the next PC with Spike."""
    m = Machine(); m.pc = C[0].pc; bad = []
    for c, after in zip(C, C[1:]):
        k = OPNAME[c.word % 128]; q = dict(ROUTE[k]); q["op"] = arithmetic(*(fields(c.word)[x] for x in ("opcode", "funct3", "funct7")))["op"] if k in ("OP", "OP_IMM") else 0; r = m.step(c.word, q)
        same = r["pc_after"] == after.pc and (not c.rd or r["wb"] == c.value) and (c.rd is not None) == bool(q["we"] and r["rd"])
        if show: print(f"{c.pc:08X}  {c.word:08X}  {k:7} A={A_SOURCE[q['a']]:3} B={B_SOURCE[q['b']]:3} WB={WB_SOURCE[q['wb']] if q['we'] else 'none':4}  " + (f"x{c.rd} Spike {c.value:08X} oracle {r['wb']:08X}" if c.rd else "no register write" + " " * 18) + f"  next {after.pc:08X}  {'PASS' if same else 'MISMATCH'}")
        if not same: bad.append((f"{c.pc:08X}", f"{c.word:08X}", c, r))
    return bad
if sys.argv[1:] == ["show"]:
    print("as -march=rv32i -mabi=ilp32; spike --isa=rv32i --priv=m --log-commits\n"); check_words(HAND)
    C, _, _ = spike("li x5,7\nli x12,11\nadd x7,x5,x12\naddi x7,x5,12\nlui x10,0x12345\nauipc x10,0x12345\njal x1,.+8\nnop\nbeq x5,x12,.+8\nbeq x5,x5,.+8\nnop\nadd x5,x5,x12\nadd x0,x5,x12\nnop\nnop", 40)
    print("\naddress   word      class   route                  destination                            next PC"); bad = replay([c for c in C if c.word][:15], True); sys.exit(bool(bad))
got = assemble([a for a, _ in HAND]); bad = [(a, f"{w:08X}", f"{g:08X}") for (a, w), g in zip(HAND, got) if w != g]; print(f"hand-predicted words against the assembler: {len(HAND)}, {len(bad)} mismatches", *bad)
r = random.Random(SEED); L = [f"li x{i},{r.randrange(-2**31, 2**31)}" for i in range(1, 32)]; x = lambda: r.randrange(32); IM = {n for n, v in I_OPS.items() if v[1] is not None}
for _ in range(1500):
    k = r.random()
    if k < .35: L.append(f"{r.choice(list(R_OPS))} x{x()},x{x()},x{x()}")
    elif k < .65: n = r.choice(list(I_OPS)); L.append(f"{n} x{x()},x{x()},{r.randrange(32) if n in IM else r.randrange(-2048, 2048)}")
    elif k < .75: L.append(f"lui x{x()},{r.randrange(2**20)}")
    elif k < .85: L.append(f"auipc x{x()},{r.randrange(2**20)}")
    elif k < .93: L.append(f"jal x{x()},.+8\nnop")
    else: L.append(f"{r.choice('beq bne blt bge bltu bgeu'.split())} x{x()},x{x()},.+8\nnop")
C, trap, _ = spike("\n".join(L) + "\nend: nop\nnop", 1650); b2 = replay(C); print(f"random program on Spike: {len(C)} instructions, {len(b2)} mismatches in rd or next PC", *b2[:3]); sys.exit(bool(bad or b2 or trap) or len(C) < 1500)
