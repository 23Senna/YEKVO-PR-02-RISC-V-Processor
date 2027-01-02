#!/usr/bin/env python3
"""Disassembly of the golden and ISA15 programs with the GNU tools. Each word must equal the hand encoding. Writes evidence/CH15/isa15_disassembly.txt."""
import re, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "CH15/model"))
from programs15 import *
P = next(x for x in ("riscv64-unknown-elf-", "riscv32-unknown-elf-", "riscv-none-elf-") if subprocess.run(["which", x + "as"], capture_output=True).returncode == 0); out = []; bad = 0
for n, s in ISA.items():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "a.s").write_text("\n".join(s.splitlines()) + "\n"); subprocess.run([P + "as", "-march=rv32i", "-mabi=ilp32", "-o", d + "/a.o", d + "/a.s"], check=True); q = subprocess.run([P + "objdump", "-d", "-M", "no-aliases,numeric", d + "/a.o"], capture_output=True, text=True, check=True).stdout
    L = [x for x in q.splitlines() if x.startswith(" ")]; ok = [int(re.match(r"\s+\w+:\s+(\w{8})", x)[1], 16) for x in L] == HAND[n]; bad += not ok; out += [n] + L + [""]; print(n, f"{len(L)} words", "PASS" if ok else "MISMATCH")
(R / "evidence/CH15/isa15_disassembly.txt").write_text("\n".join(out)); sys.exit(bool(bad))
