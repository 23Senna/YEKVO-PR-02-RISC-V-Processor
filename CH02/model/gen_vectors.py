import random
from pathlib import Path
from comb import *
out = Path(__file__).resolve().parents[2] / "evidence/CH02/vectors"; out.mkdir(parents=True, exist_ok=True)
r = random.Random(SEED); B = [0, 1, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]
p = [(a, b) for a in B for b in B] + [(r.getrandbits(32), r.getrandbits(32)) for _ in range(300)] + [(x, x) for x in (r.getrandbits(32) for _ in range(20))]
(out / "compare.txt").write_text("".join("%08x %08x %d %d %d\n" % (a, b, *compare(a, b)) for a, b in p))
W = [0x003100B3, 0x00012083, 0x00112223, 0x00000013]
W += [(i << 15) | ((31 - i) << 20) | (((i + 7) % 32) << 7) | 0x33 for i in range(32)] + [r.getrandbits(32) for _ in range(60)]
v = [(w, s, *route(w, s)) for w in W for s in range(4)]
(out / "router.txt").write_text("".join("%08x %d %d %08x %d\n" % x for x in v))
dif = sum(compare(a, b)[1] != compare(a, b)[2] for a, b in p)
print(f"seed {SEED}: {len(p)} compare vectors ({dif} where signed and unsigned differ), {len(v)} router vectors")
for s in range(3): assert {x[2] for x in v if x[1] == s} == set(range(32)), "not all indices covered"
print("router vectors cover all 32 indices on each legal selector")
