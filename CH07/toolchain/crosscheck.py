#!/usr/bin/env python3
"""Compare the control-flow oracle with the GNU assembler and with Spike, the RISC-V ISA simulator.
crosscheck.py        hand-predicted words, then a random branch and jump program run on Spike
crosscheck.py show   print the ISA7 examples: disassembly, Spike transition and oracle transition"""
import random, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
from control_flow_model import *
P = "riscv64-unknown-elf-"; BASE = 0x80000000
def run(*c): return subprocess.run(c, check=True, capture_output=True, text=True).stdout
def spike(asm, count):
    """Assemble, run on Spike. Returns [(pc, word, rd or None, value)] in commit order, the trap lines and the disassembly."""
    d = Path(tempfile.mkdtemp()); (d / "t.s").write_text(".option norelax\n.option norvc\n.globl _start\n_start:\n" + asm + "\n"); e = str(d / "t.elf")
    run(P + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(d / "t.o"), str(d / "t.s")); run(P + "ld", "-N", "-m", "elf32lriscv", "--no-relax", f"-Ttext={BASE:#x}", "-o", e, str(d / "t.o"))
    subprocess.run(["spike", "--isa=rv32i", "--priv=m", f"-m{BASE:#x}:0x100000", "-l", "--log-commits", f"--log={d / 'log'}", f"--instructions={count}", e], capture_output=True, timeout=60)
    log = (d / "log").read_text(); C = [(int(p, 16), int(w, 16), int(x) if x else None, int(v, 16) if v else 0) for p, w, x, v in re.findall(r"^core +0: 3 0x(\w+) \(0x(\w+)\)(?: x(\d+) +0x(\w+))?", log, re.M)]
    return [c for c in C if c[0] >= BASE], [l.strip() for l in log.splitlines() if "exception" in l or "epc" in l or "tval" in l], [l for l in run(P + "objdump", "-d", "-M", "no-aliases,numeric", e).splitlines() if ":\t" in l]
def compare(C):
    """Predict the address after every committed instruction from the register values Spike has written so far."""
    reg = [0] * 32; bad = []; n = {}
    for (pc, w, rd, v), after in zip(C, C[1:]):
        t = execute(pc, w, reg)
        if t["next"] != after[0]: bad.append((f"{pc:08X}", f"{w:08X}", f"Spike {after[0]:08X}", f"oracle {t['next']:08X}"))
        if t["cls"]:
            k = t["cls"] + ("" if t["cls"] != "branch" else " taken" if t["taken"] else " not taken"); n[k] = n.get(k, 0) + 1
            if rd and v != t["link"]: bad.append((f"{pc:08X}", "link", f"{v:08X}", f"{t['link']:08X}"))
        if rd: reg[rd] = v
    return n, bad
HAND = [("bne x5,x6,.-8", 0xFE629CE3), ("blt x10,x11,.+16", 0x00B54863), ("bltu x10,x11,.+16", 0x00B56863), ("jal x1,.+32", 0x020000EF), ("jalr x0,4(x1)", 0x00408067), ("jal x0,.+6", 0x0060006F)]
def hand():
    d = Path(tempfile.mkdtemp()); (d / "t.s").write_text(".option norelax\n.option norvc\nnop\nnop\n" + "\n".join(a for a, _ in HAND) + "\n" + "nop\n" * 12)
    run(P + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(d / "t.o"), str(d / "t.s")); run(P + "ld", "-m", "elf32lriscv", "--no-relax", "-Ttext=0", "-e0", "-o", str(d / "t.elf"), str(d / "t.o")); run(P + "objcopy", "-O", "binary", "-j", ".text", str(d / "t.elf"), str(d / "t.bin"))
    b = (d / "t.bin").read_bytes(); return [int.from_bytes(b[i:i + 4], "little") for i in range(8, 8 + 4 * len(HAND), 4)]
if sys.argv[1:] == ["show"]:
    print("as -march=rv32i -mabi=ilp32; spike --isa=rv32i --priv=m --log-commits\n")
    print("instruction         predicted  assembler"); [print(f"{a:19} {w:08X}   {g:08X}  {'PASS' if w == g else 'MISMATCH'}") for (a, w), g in zip(HAND, hand())]
    C, trap, D = spike("li x5,2\nli x6,0\nloop: addi x5,x5,-1\nnop\nbne x5,x6,loop\nli x10,-1\nli x11,1\nblt x10,x11,.+8\nnop\nbltu x10,x11,.+8\nnop\njal x1,.+8\nnop\nla x1,back+1\njalr x0,0(x1)\nnop\nback: nop\njal x0,.+6", 60); reg = [0] * 32
    print("\naddress    word      class   Spike next  oracle next  link")
    for (pc, w, rd, v), a in zip(C, C[1:] + [None]):
        t = execute(pc, w, reg)
        if t["cls"]: print(f"{pc:08X}  {w:08X}  {t['cls']:7} {f'{a[0]:08X}' if a else 'trap    '}    {t['next']:08X}     {t['link']:08X}")
        if rd: reg[rd] = v
    pc = C[-1][0]; last = next(l for l in D if l.endswith("+6") or "jal\tx0" in l); print(f"\nmisaligned jump, last line of the program: {last.strip()}"); print("\n".join(trap[:2])); sys.exit()
got = hand(); bad = [(a, f"{w:08X}", f"{g:08X}") for (a, w), g in zip(HAND, got) if w != g]; print(f"hand-predicted words against the assembler: {len(HAND)}, {len(bad)} mismatches", *bad)
r = random.Random(SEED); E = [0, 1, -1, 2**31 - 1, -2**31, 5]; A = []
for i in range(700):
    k = r.random(); a, b = r.randrange(5, 32), r.randrange(5, 32); A.append(f"li x{a},{r.choice(E + [r.randrange(-2**31, 2**31)])}"); A.append(f"li x{b},{r.choice(E)}" if r.random() < .5 else f"mv x{b},x{a}")
    if k < .7: op = r.choice("beq bne blt bge bltu bgeu".split()); A.append(f"{op} x{a},x{b},1f\nnop\n1:")
    elif k < .8: A.append(f"j 2f\n1: nop\nj 3f\n2: {r.choice('beq bge bgeu'.split())} x{a},x{a},1b\n3:")
    elif k < .9: A.append(f"jal x{r.randrange(5)},1f\nnop\n1:")
    else: o = r.randrange(-60, 60) * 2; A.append(f"la x{a},1f+{o + 1}\njalr x{r.randrange(5)},{-o}(x{a})\nnop\n1:")
C, trap, _ = spike("\n".join(A) + "\nnop", 9000); n, b2 = compare(C[:-1] if not trap else C); total = sum(n.values())
print(f"random program on Spike: {len(C)} instructions committed, {total} control transfers {dict(sorted(n.items()))}, {len(b2)} mismatches with the oracle", *b2[:4]); sys.exit(bool(bad or b2) or total < 650)
