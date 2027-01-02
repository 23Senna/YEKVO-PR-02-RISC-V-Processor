#!/usr/bin/env python3
"""Hand-encoded words against the GNU assembler; the programs on Spike against the step model."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH15/model"), str(R / "CH11/toolchain"), str(R / "common/scripts")]
import spike as sp
from crosscheck import on_spike
from programs15 import *
bad = 0; src = {"GOLDEN": GOLDEN, "PRIORITY": PRIORITY, **ISA}
for n, words in HAND.items(): L = src[n].splitlines(); got = sp.assemble(L); ok = got == words == list(assemble(src[n]).values()); bad += not ok; print(f"{n:10} {len(L):2} words, hand = GNU assembler = own assembler: {'PASS' if ok else 'MISMATCH ' + ' '.join(f'{a:08X}' for a in got)}")
DATA = sp.BASE + 0x10000; init = {**{k: v for k, v in R1.items() if k != 10}, 10: DATA + 0x80}; pre = ["lui x8,0x80ff8", "addi x8,x8,-255", "sw x8,0(x10)", "lui x8,0x9abc8", "addi x8,x8,0xde", "sw x8,4(x10)"]
for n, s_ in src.items(): k, b, s, rows, c = on_spike((pre if n in ("ISA15-003", "ISA15-004") else []) + s_.splitlines(), init, DATA); bad += len(b); print(f"{n:10} Spike: {k} instructions, {len(b)} differences", "  ".join(f"x{i}={s.x[i]:08X}" for i in range(5, 9)))
print("PASS" if not bad else "MISMATCH"); sys.exit(bool(bad))
