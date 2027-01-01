#!/usr/bin/env python3
"""Hand-encoded words of the ISA13 programs against the GNU assembler; the legal instructions of these programs on Spike against the step model."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH13/model"), str(R / "CH11/model"), str(R / "CH11/toolchain"), str(R / "common/scripts")]
import spike as sp
from crosscheck import on_spike
from programs13 import *
bad = 0
for n, (src, g, m, x) in ISA.items():
    L = [q.split("#")[0].strip() for q in src.splitlines()]; got = sp.assemble(L); ok = got == HAND[n] == list(assemble(src).values()); bad += not ok; print(f"{n:11} {len(L)} words, hand = GNU assembler = own assembler: {'PASS' if ok else 'MISMATCH'}")
DATA = sp.BASE + 0x10000; B = DATA + 0x40
for n, src, init in (("ISA13-001", ["add x3,x1,x2"], {1: 0x15, 2: 0x27}), ("ISA13-002", ["sw x8,0(x10)", "sw x9,4(x10)", *ISA["ISA13-002"][0].splitlines()], {8: W1, 9: W2, 10: B}), ("ISA13-003", [*ISA["ISA13-003"][0].splitlines()[:-1], "lw x12,0(x10)", "lw x13,4(x10)"], {10: B, 11: 0xA1B2C3D4}), ("ISA13-004", ISA["ISA13-004"][0].splitlines()[:-1], {1: 5, 2: 5})):
    k, b, s, rows, c = on_spike(src, {**init, 27: 0}, DATA); bad += len(b); print(f"{n:11} Spike: {k} instructions, {len(b)} differences", "x12 = %08X x13 = %08X" % (s.x[12], s.x[13]) if n == "ISA13-003" else "")
print("PASS" if not bad else "MISMATCH"); sys.exit(bool(bad))
