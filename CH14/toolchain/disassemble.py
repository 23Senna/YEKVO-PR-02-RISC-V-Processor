#!/usr/bin/env python3
"""Disassembly of the Chapter 14 programs by GNU objdump, compared with the hand-encoded words. Writes evidence/CH14/isa14_disassembly.txt."""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH14/model"), str(R / "common/scripts")]
import spike as sp
from programs14 import *
o, bad = [subprocess.run([sp.P + "objdump", "--version"], capture_output=True, text=True).stdout.splitlines()[0], "Every program starts at address 0 here; GOLDEN runs at 1000 in the tests.", ""], 0
for n, words in HAND.items():
    src = GOLDEN if n == "GOLDEN" else ISA.get(n) or OUTSIDE[n][0]; L = [q.strip() for q in src.splitlines() if not q.startswith(".org")]; d, e = sp.build("\n".join(L), 0)
    T = [l.split("\t") for l in sp.run(sp.P + "objdump", "-d", "-M", "no-aliases,numeric", e).splitlines() if ":\t" in l][:len(L)]; ok = [int(t[1], 16) for t in T] == words; bad += not ok
    o += [f"{n}: {len(L)} instructions, hand-encoded words equal: {'PASS' if ok else 'MISMATCH'}"] + [f"  {t[0].strip():>4} {t[1].strip()}  {' '.join(t[2:]):32} source: {q}" for t, q in zip(T, L)] + [""]
(R / "evidence/CH14/isa14_disassembly.txt").write_text("\n".join(o), newline="\n"); print("\n".join(o)); sys.exit(bool(bad))
