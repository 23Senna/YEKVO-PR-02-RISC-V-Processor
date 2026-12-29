import random
from pathlib import Path
from bits import SEED, mask
out = Path(__file__).resolve().parents[2] / "evidence/CH01/vectors"; out.mkdir(parents=True, exist_ok=True)
r = random.Random(SEED); M = mask(32); rnd = lambda: r.getrandbits(32)
pat = [0, M, 0xAAAAAAAA, 0x55555555] + [1 << i for i in range(32)]
pairs = [(a, b) for a in pat[:4] for b in pat[:4]] + [(1 << i, M) for i in range(32)] + [(M, 1 << i) for i in range(32)] + [(rnd(), rnd()) for _ in range(200)]
def expect(op, a, b):  # per-bit truth table, one bit at a time
    T = {0: "0001", 1: "0111", 2: "0110", 3: "1100"}[op]
    return sum(int(T[2 * (a >> i & 1) + (b >> i & 1)]) << i for i in range(32))
(out / "mask_unit.txt").write_text("".join(f"{op:x} {a:08x} {b:08x} {expect(op, a, b):08x}\n" for op in range(4) for a, b in pairs))
ins = [(0x003100B3, 0x7F), (0xFFF28293, 0x7F), (0x00000013, 0x7F), (0, 0), (M, M), (M, 0), (0x80000000, 0x80000000), (0xFFFF0000, 0x0000FFFF)] + [(rnd(), rnd()) for _ in range(200)]
sel = lambda w, m: sum(1 << i for i in range(32) if (w >> i) % 2 and (m >> i) % 2)
(out / "bit_mask.txt").write_text("".join(f"{w:08x} {m:08x} {sel(w, m):08x} {int(sel(w, m) != 0)}\n" for w, m in ins))
print(f"seed {SEED}: {4 * len(pairs)} mask-unit vectors, {len(ins)} bit-mask vectors (200 random)")
