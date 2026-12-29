#!/usr/bin/env python3
"""Compare the encoder with the GNU assembler, an oracle that shares nothing with this project.
crosscheck.py        exact hand predictions plus 600 random instructions
crosscheck.py show   print the commands and the disassembly of the named examples"""
import random, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
from rv32i import *
P = "riscv64-unknown-elf-"
def run(*c): return subprocess.run(c, check=True, capture_output=True, text=True).stdout
def assemble(lines, show=False):
    d = Path(tempfile.mkdtemp()); (d / "t.s").write_text(".option norelax\n.option norvc\n.globl _start\n_start:\n" + "\n".join(lines) + "\n")
    run(P + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(d / "t.o"), str(d / "t.s")); run(P + "ld", "-m", "elf32lriscv", "--no-relax", "-Ttext=0", "-o", str(d / "t.elf"), str(d / "t.o"))
    run(P + "objcopy", "-O", "binary", "-j", ".text", str(d / "t.elf"), str(d / "t.bin")); raw = (d / "t.bin").read_bytes()
    if show: print("\n".join(l for l in run(P + "objdump", "-d", "-M", "no-aliases", str(d / "t.elf")).splitlines() if ":\t" in l))
    return [int.from_bytes(raw[i:i + 4], "little") for i in range(0, len(raw), 4)]
NAMED = [("add x7,x5,x12", 0x00C283B3), ("sub x7,x5,x12", 0x40C283B3), ("addi x5,x0,2047", 0x7FF00293), ("addi x5,x0,-2048", 0x80000293), ("addi x5,x6,-1", 0xFFF30293), ("sw x12,8(x5)", 0x00C2A423),
         ("beq x5,x12,.+16", 0x00C28863), ("lui x7,0x12345", 0x123453B7), ("jal x1,.+2048", 0x001000EF), ("srai x10,x11,4", 0x4045D513)]
if sys.argv[1:] == ["show"]:
    print(run(P + "as", "--version").splitlines()[0]); print("as -march=rv32i -mabi=ilp32; ld --no-relax -Ttext=0; objdump -d -M no-aliases\n"); got = assemble([a for a, _ in NAMED], True); print()
    for (a, w), g in zip(NAMED, got): print(f"{a:18} predicted {w:08X}  assembler {g:08X}  {'PASS' if w == g else 'MISMATCH'}")
    sys.exit()
r = random.Random(SEED); L = list(NAMED); x = lambda: r.randrange(32)
for _ in range(100):
    n = r.choice(list(R_OPS)); a, c, d = x(), x(), x(); L.append((f"{n} x{d},x{a},x{c}", enc_r(*R_OPS[n][:2], d, a, c)))
    n = r.choice(list(I_OPS)); f3, f7, _c = I_OPS[n]; a, d = x(), x(); v = r.randrange(-2048, 2048) if f7 is None else r.randrange(32); L.append((f"{n} x{d},x{a},{v}", enc_i(v if f7 is None else f7 * 32 + v, a, f3, d)))
    v, a, c = r.randrange(-2048, 2048), x(), x(); L.append((f"sw x{c},{v}(x{a})", enc_s(v, c, a, 2)))
    v, a, c = r.randrange(-4096, 4096, 2), x(), x(); L.append((f"beq x{a},x{c},.+({v})", enc_b(v, c, a, 0)))
    v, d = r.randrange(2**20), x(); L.append((f"lui x{d},{v}", enc_u(v, d)))
    v, d = r.randrange(-2**20, 2**20, 2), x(); L.append((f"jal x{d},.+({v})", enc_j(v, d)))
got = assemble([a for a, _ in L]); bad = [(a, f"{w:08X}", f"{g:08X}") for (a, w), g in zip(L, got) if w != g]
print(f"assembler cross-check: {len(L)} instructions, {len(bad)} mismatches"); print(*bad[:5], sep="\n"); sys.exit(bool(bad) or len(got) != len(L))
