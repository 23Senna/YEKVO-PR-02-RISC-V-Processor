#!/usr/bin/env python3
"""Compare hand-predicted words with the GNU assembler, and the memory oracle with Spike.
crosscheck.py        words, then a random load/store program
crosscheck.py show   the mini-project on Spike next to the oracle"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "model"), str(Path(__file__).resolve().parents[2] / "common/scripts")]
from memory_model import *
from spike import *
HAND = [("lb x10,0(x5)", 0x00028503), ("lbu x11,0(x5)", 0x0002C583), ("lh x10,2(x5)", 0x00229503), ("lhu x11,2(x5)", 0x0022D583), ("lw x0,0(x5)", 0x0002A003), ("sb x6,1(x5)", 0x006280A3), ("sh x9,2(x5)", 0x00929123), ("sw x3,4(x5)", 0x0032A223)]
def same(c, q):
    n = {"SB": 1, "SH": 2, "SW": 4}.get(q["name"]); ok = c.pc == q["pc"] and (not c.rd or q["wb"] == c.value) and (c.rd is not None or not q["commit"] or q["rd"] == 0)
    if q["name"]: ok = ok and c.addr == q["alu"]
    if n: ok = ok and c.data == q["d2"] % 256 ** n
    return ok
if sys.argv[1:] == ["show"]:
    print("as -march=rv32i -mabi=ilp32; spike --isa=rv32i --priv=m --log-commits\n"); check_words(HAND); DATA = BASE + 0x10000
    src = [t for t, _ in MINI]; src[0] = "lui x5,0x80010"; asm = "\n".join(src) + "\nend: j end\n.org 0x10000\n.word 0x11223344, 0"
    C, trap, _ = spike(asm, 20); m = MemCore([0x11223344, 0]); m.pc = BASE; bad = 0
    print("\nMini-project on Spike, data at 80010000 (Chapter 10 uses 00000100)")
    for c, t in zip(C[:14], src):
        q = m.step(enc_u(0x80010, 5) if t[:3] == "lui" and "x5" in t else c.word); k = same(c, q); bad += not k
        a = f"x{c.rd} = {c.value:08X}" if c.rd else ""; b = f"address {c.addr:08X}" if c.addr is not None else ""; d = f"data {c.data:X}" if c.data is not None else ""
        print(f"{c.pc - BASE:04X}  {t:18} {a or b + ' ' + d:36} oracle {'x%d = %08X' % (q['rd'], q['wb']) if a else 'address %08X data %X' % (q['alu'], q['d2'] % 256 ** {'SB': 1, 'SH': 2, 'SW': 4}[q['name']]) if q['write'] else 'address %08X' % q['alu']:34} {'PASS' if k else 'MISMATCH'}")
    q = m.step(MINI[-1][1]); print(f"0038  lw x14,2(x5)       Spike: {trap[0].split('exception ')[1].split(',')[0] if trap else 'no trap'}; oracle: misaligned = {q['status'][3]}, PC stays {m.pc - BASE:04X}"); sys.exit(bool(bad or not trap))
got = assemble([a for a, _ in HAND]); bad = [(a, f"{w:08X}", f"{g:08X}") for (a, w), g in zip(HAND, got) if w != g]; print(f"predicted words against the assembler: {len(HAND)}, {len(bad)} mismatches", *bad)
r = random.Random(SEED + 1); P_ = [w for i in range(1, 28) for w in (enc_u(r.getrandbits(20), i), enc_i(r.randrange(-2048, 2048), i, 0, i))]; x = lambda: r.randrange(32)
for k in range(3000):
    if k % 60 == 0: P_ += [w for i in BASES for w in (enc_u(0x80010, i), enc_i(r.randrange(16, 500) * 4, i, 0, i))]
    p = r.random(); v = r.choice(list(R_OPS.values())); P_.append(random_access(r, True) if p < .75 else enc_r(v[0], v[1], r.randrange(28), x(), x()) if p < .92 else enc_i(r.randrange(-2048, 2048), x(), 0, r.randrange(28)))
C, trap, _ = spike("\n".join(f".word {w:#x}" for w in P_) + "\nend: j end\n.org 0x11000\n.word 0", len(P_) + 5); C = C[:len(P_)]; m = MemCore(); m.pc = BASE; Q = [(c, m.step(c.word)) for c in C]; bad2 = sum(not same(c, q) for c, q in Q)
print(f"random program on Spike: {len(C)} instructions, {sum(q['read'] for _, q in Q)} loads, {sum(q['write'] for _, q in Q)} stores, {bad2} mismatches in PC, rd, value, address or store data"); sys.exit(bool(bad or bad2 or trap or len(C) < 3000))
