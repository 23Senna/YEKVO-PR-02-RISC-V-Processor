import random
from pathlib import Path
from alu_model import *
out = Path(__file__).resolve().parents[2] / "evidence/CH04/vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED); L = []; sep = {}
for op in range(16):
    p = [(a, b) for a in MANDATORY for b in MANDATORY] + [(a, s) for a in MANDATORY for s in (15, 31, 32, 33, 0x12345621, 0xFFFFFFE0)] + [(r.getrandbits(32), r.getrandbits(32)) for _ in range(200)]
    for a, b in p:
        m = alu(op, a, b); L.append((op, "%x %08x %08x %08x %d %d %d %d %d\n" % (op, a, b, *m.values())))
        if op < 2: sep.setdefault((op, m["carry"], m["overflow"]), 0); sep[op, m["carry"], m["overflow"]] += 1
for n, ok in (("alu", range(16)), ("addsub", (0, 1)), ("shift_compare", range(5, 10))): (out / f"{n}.txt").write_text("".join(l for o, l in L if o in ok))
assert len(sep) == 8, "all carry/overflow combinations must occur for ADD and SUB"
print(f"seed {SEED}: {len(L)} ALU vectors, 200 random per code; carry/overflow classes for ADD and SUB: {sep}")
