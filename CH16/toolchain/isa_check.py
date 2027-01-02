#!/usr/bin/env python3
"""Hand-encoded words against the GNU assembler; the programs on Spike against the step model. Writes the disassembly of the ISA16 programs."""
import subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH16/model"), str(R / "CH11/toolchain"), str(R / "common/scripts")]
import spike as sp
from crosscheck import on_spike
from programs16 import *
bad = 0
for n, words in HAND16.items(): L = ISA16[n].splitlines(); got = sp.assemble(L); ok = got == words == list(assemble(ISA16[n]).values()); bad += not ok; print(f"{n:11} {len(L)} words, hand = GNU assembler = own assembler: {'PASS' if ok else 'MISMATCH ' + ' '.join(f'{a:08X}' for a in got)}")
DATA = sp.BASE + 0x10000; init = {**{k: v for k, v in R16.items() if k not in (9, 10)}, 10: DATA + 0x80}; pre = ["lui x8,0x80ff8", "addi x8,x8,-255", "sw x8,0(x10)", "sw x0,16(x10)", "addi x8,x0,0x444"]
for n, s_ in ISA16.items(): k, b, s, rows, c = on_spike((pre if "lw" in s_ else []) + s_.splitlines(), init, DATA); bad += len(b); print(f"{n:11} Spike: {k} instructions, {len(b)} differences", "  ".join(f"x{i}={s.x[i]:08X}" for i in (1, 6, 7, 8)))
out = []
with tempfile.TemporaryDirectory() as d:
    for n, s_ in ISA16.items():
        p = Path(d); (p / "a.s").write_text("\n".join(s_.splitlines()) + "\n"); pfx = next(x for x in ("riscv64-unknown-elf-", "riscv32-unknown-elf-", "riscv-none-elf-") if subprocess.run(["which", x + "as"], capture_output=True).returncode == 0)
        subprocess.run([pfx + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(p / "a.o"), str(p / "a.s")], check=True); q = subprocess.run([pfx + "objdump", "-d", "-M", "no-aliases,numeric", str(p / "a.o")], capture_output=True, text=True, check=True).stdout; out += [n] + [x for x in q.splitlines() if x.startswith(" ")] + [""]
(R / "evidence/CH16").mkdir(parents=True, exist_ok=True); (R / "evidence/CH16/isa16_disassembly.txt").write_text("\n".join(out)); print("PASS" if not bad else "MISMATCH"); sys.exit(bool(bad))
