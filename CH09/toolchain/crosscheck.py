#!/usr/bin/env python3
"""Compare hand-predicted words with the GNU assembler, and the control oracle with Spike.
crosscheck.py        words, then a random program whose routes are chosen by the oracle from the instruction word
crosscheck.py show   run the mini-project on Spike and print it next to the oracle"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "model"), str(Path(__file__).resolve().parents[2] / "common/scripts")]
from control_oracle import *
from spike import *
HAND = [("jalr x1,8(x5)", 0x008280E7), ("beq x5,x12,.+16", 0x00C28863), ("lw x10,12(x5)", 0x00C2A503)] + [(t.replace("+", ".+") if t[0] in "bj" and "(" not in t else t, w) for _, t, w in PROGRAM]
def replay(C, m, show=()):
    bad = 0
    for c, after in zip(C, C[1:]):
        q = m.step(c.word); same = c.pc == q["pc"] and q["pc_after"] == after.pc and q["commit"] == (c.rd is not None or (q["control"]["rf_we"] and q["rd"] == 0)) and (not c.rd or q["wb"] == c.value); bad += not same
        if show: print(f"{c.pc - BASE:04X}  {show.get(c.pc - BASE, ''):16} {q['cls']:7} " + (f"x{c.rd} Spike {c.value:08X} oracle {q['wb']:08X}" if c.rd else f"{'no register write':34}") + f" next {after.pc - BASE:04X}  {'PASS' if same else 'MISMATCH'}")
    return bad
if sys.argv[1:] == ["show"]:
    print("as -march=rv32i -mabi=ilp32; spike --isa=rv32i --priv=m --log-commits\n"); check_words(HAND)
    C, _, _ = spike("\n".join(t.replace("+", ".+") if t[0] in "bj" and "(" not in t else t for _, t, _ in PROGRAM) + "\nend: j end", 25); C = [c for c in C if c.pc <= BASE + 0x3C]; m = Core(); m.pc = BASE
    print("\nMini-project on Spike, addresses relative to 0x80000000"); bad = replay(C, m, {p: t for p, t, _ in PROGRAM}); q = m.step(C[-1].word); print(f"003C  lw x10,12(x5)    Spike executes the load; Chapter 9: deferred={q['control']['deferred']}, register write={int(q['commit'])}, PC stays {m.pc - BASE:04X}"); sys.exit(bool(bad))
got = assemble([a for a, _ in HAND]); bad = [(a, f"{w:08X}", f"{g:08X}") for (a, w), g in zip(HAND, got) if w != g]; print(f"predicted words against the assembler: {len(HAND)}, {len(bad)} mismatches", *bad)
mem, _, S = random_program(3000, seed=SEED + 1); init = [enc_u(v, i) for i, v in zip(range(1, 32), (random.Random(SEED + i).getrandbits(20) for i in range(31)))]; top = max(mem) // 4 + 1
# the same program at another base address with other register values: stop at the first transfer that leaves it
C, trap, _ = spike("\n".join(f".word {w:#x}" for w in init + [mem.get(4 * i, 0x6F) for i in range(top)]), 3100); m = Core(); m.pc = BASE; n = replay([c for c in C if c.word != 0x6F], m) if C else 1
print(f"random program on Spike: {len([c for c in C if c.word != 0x6F])} instructions, {n} mismatches in PC, rd or value"); sys.exit(bool(bad or n))
