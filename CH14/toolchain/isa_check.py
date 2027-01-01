#!/usr/bin/env python3
"""Hand-encoded words against the GNU assembler; the three programs inside the profile on Spike against the step model."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH14/model"), str(R / "CH11/toolchain"), str(R / "common/scripts")]
import spike as sp
from crosscheck import on_spike
from programs14 import *
bad = 0
for n, words in HAND.items():
    src = GOLDEN if n == "GOLDEN" else ISA.get(n) or OUTSIDE[n][0]; L = [q.strip() for q in src.splitlines() if not q.startswith(".org")]; got = sp.assemble(L); ok = got == words == list(assemble(src).values()); bad += not ok; print(f"{n:10} {len(L):2} words, hand = GNU assembler = own assembler: {'PASS' if ok else 'MISMATCH ' + ' '.join(f'{a:08X}' for a in got)}")
DATA = sp.BASE + 0x10000; B = DATA + 0x80; init = {**{k: v for k, v in R0.items() if k != 10}, 10: B, 27: 0}
pre = ["lui x8,0x80ff8", "addi x8,x8,-255", "sw x8,0(x10)", "lui x8,0x9abc8", "addi x8,x8,0xde", "sw x8,4(x10)"]   # the two data words
for n, src in (("GOLDEN", GOLDEN.splitlines()[1:]), ("ISA14-001", ISA["ISA14-001"].splitlines()), ("ISA14-002", pre + ISA["ISA14-002"].splitlines()), ("ISA14-003", ISA["ISA14-003"].splitlines() + ["lw x1,-4(x10)", "lw x2,0(x10)", "lw x3,4(x10)", "lw x4,8(x10)", "lw x5,12(x10)", "lw x6,16(x10)"])):
    k, b, s, rows, c = on_spike(src, init, DATA); bad += len(b); print(f"{n:10} Spike: {k} instructions, {len(b)} differences", "  ".join(f"{s.x[i]:08X}" for i in range(1, 7)) if n == "ISA14-003" else "")
print("PASS" if not bad else "MISMATCH"); sys.exit(bool(bad))
