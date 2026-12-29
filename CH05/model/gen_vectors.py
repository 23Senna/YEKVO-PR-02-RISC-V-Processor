import random, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / "CH04/model"))
from alu_model import alu
from regfile_model import *
out = root / "evidence/CH05/vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED)
rf = RegFile(); L = []
def step(we, wa, wd, a, b):
    p = rf.read_pair(a, b); rf.write(we, wa, wd); q = rf.read_pair(a, b)
    assert None not in p + q, "a check may not depend on an unwritten register"
    L.append("%d %d %08x %d %d %08x %08x %08x %08x\n" % (we, wa, wd, a, b, *p, *q))
for i in range(1, 32): step(1, i, 0x01010101 * i, i - 1, 0)                 # initialize x1..x31
for x in ((1,5,0x12345678,1,2), (1,12,0xCAFEBABE,1,2), (0,0,0,5,12), (0,0,0,12,5), (0,0,0,5,5), (1,0,0xDEADBEEF,0,0), (0,5,0xFFFFFFFF,5,12), (1,5,9,5,12), (1,12,10,5,12), (1,7,0xA5A5A5A5,7,7), (0,0,0,31,31), (1,31,0x80000001,31,1)): step(*x)
nd = len(L)
for _ in range(1000):
    a = r.randrange(32); b = a if r.random() < .15 else r.randrange(32); w = r.choice((a, b)) if r.random() < .3 else r.randrange(32); step(int(r.random() < .7), w, r.getrandbits(32), a, b)
(out / "regfile.txt").write_text("".join(L))
rf = RegFile(); S = []
def use(we, wa, wd, a, b, op):
    rf.write(we, wa, wd); p, q = rf.read_pair(a, b); assert None not in (p, q); S.append("%d %d %08x %d %d %x %08x %08x %08x %d %d %d %d %d\n" % (we, wa, wd, a, b, op, p, q, *alu(op, p, q).values()))
for i, d in ((5, 7), (12, 11), (1, 5), (2, 3), (3, 0xFFFFFFFF), (4, 0x80000000), (10, 0x20), (11, 4)): use(1, i, d, 0, 0, 0)
for a, b, op in ((5,12,0), (1,2,0), (1,2,1), (2,1,1), (1,2,2), (1,2,3), (1,2,4), (1,11,5), (3,11,6), (4,11,6), (4,11,7), (1,10,5), (3,1,8), (3,1,9), (4,1,8), (4,1,9), (0,1,0), (1,0,0), (0,0,3), (3,3,1), (1,2,10), (3,4,15)): use(0, 0, 0, a, b, op)
for i in range(1, 32): use(1, i, r.getrandbits(32), i, 0, 0)
for _ in range(600): use(int(r.random() < .5), r.randrange(32), r.getrandbits(32), r.randrange(32), r.randrange(32), r.randrange(16))
(out / "slice.txt").write_text("".join(S)); print(f"seed {SEED}: {len(L)} register-file cycles ({nd} directed, 1000 random), {len(S)} slice cycles")
