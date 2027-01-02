#!/usr/bin/env python3
"""ISA17-001: hand-encoded words against the GNU assembler, disassembly, image hash, and the Chapter 17 programs on Spike against the step model.
Spike has no memory at address 0, so there the data base register x10 points to its RAM and the golden store uses 0(x10)."""
import hashlib, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH17/model"), str(R / "CH11/toolchain"), str(R / "common/scripts")]
import spike as sp
from crosscheck import on_spike
from programs17 import *
bad = 0; L = GOLDEN17.splitlines(); g = sp.assemble(L); own = list(assemble(GOLDEN17).values()); src = R / "CH17/programs/golden.s"; hx = R / "CH17/programs/golden.hex"; ev = R / "evidence/CH17"; ev.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    d = Path(d); subprocess.run([sp.P + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(d / "a.o"), str(src)], check=True); subprocess.run([sp.P + "ld", "-m", "elf32lriscv", "-Ttext=0", "-o", str(d / "a"), str(d / "a.o")], check=True); subprocess.run([sp.P + "objcopy", "-O", "binary", str(d / "a"), str(d / "b")], check=True)
    b = (d / "b").read_bytes(); dis = subprocess.run([sp.P + "objdump", "-d", "-M", "no-aliases,numeric", str(d / "a")], capture_output=True, text=True, check=True).stdout
file_ = [int.from_bytes(b[i:i + 4], "little") for i in range(0, len(b), 4)]; ok = g == HAND17 == own == file_ == [int(x, 16) for x in hx.read_text().split()]; bad += not ok; print(f"golden program: {len(L)} words, hand = GNU assembler = own assembler = golden.s = golden.hex: {'PASS' if ok else 'MISMATCH'}")
H = f"golden.s    sha256 {hashlib.sha256(src.read_bytes()).hexdigest()}\ngolden.bin  sha256 {hashlib.sha256(b).hexdigest()}\ngolden.hex  sha256 {hashlib.sha256(hx.read_bytes()).hexdigest()}"; print(H)
(ev / "isa17_disassembly.txt").write_text("\n".join(x for x in dis.splitlines() if ":" in x and "file format" not in x and "Disassembly" not in x) + "\n\n" + H + "\n", newline="\n")
DATA = sp.BASE + 0x10000; init = {**{k: v for k, v in R16.items() if k not in (9, 10)}, 10: DATA + 0x80}; T = {"golden": GOLDEN17.replace("0(x0)", "0(x10)"), "store_chain": CHAIN, "commit_mix": MIX, **DIRECTED}
for n, s_ in T.items(): k, e, s, rows, c = on_spike(s_.splitlines(), init, DATA); bad += len(e); print(f"{n:18} Spike: {k} instructions, {len(e)} differences")
print("PASS" if not bad else "MISMATCH"); sys.exit(bool(bad))
