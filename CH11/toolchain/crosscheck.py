#!/usr/bin/env python3
"""Independent checks with the GNU assembler and Spike.
crosscheck.py        hand-predicted words, all program images, 60 random programs on Spike
crosscheck.py show   Programs A to C: words and Spike results next to the reference"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "CH11/model"), str(R / "common/scripts")]
from concurrent.futures import ThreadPoolExecutor
import spike as sp
from programs import *
HAND = {"A": [0x00500093, 0x00700113, 0x002081B3, 0x40118233, 0x002242B3], "B": [0x04000093, 0x11223137, 0x34410113, 0x0020A023, 0x00008183, 0x0030C203, 0x00209283, 0x0000A303, 0x0000A003], "C": [0x00300093, 0xFFF08093, 0xFE009EE3, 0x008002EF, 0x06300313, 0x00700393]}
ev = R / "evidence/CH11/programs"; ev.mkdir(parents=True, exist_ok=True); SRC = {"A": A, "B": B, "C": C}
gnu = lambda src: sp.assemble([l for l in src if l.strip()])
def li(i, v): h = (v + 0x800) >> 12 & 0xFFFFF; return [f"lui x{i},0x{h:x}", f"addi x{i},x{i},{s32((v - (h << 12)) % M)}"]
def on_spike(src, init, data):
    """Registers are set by a short prologue. Every committed instruction is replayed in the reference model. Returns commits and differences."""
    pro = [l for i, v in init.items() if i != 30 for l in li(i, v)] + ["auipc x30,0", "addi x30,x30,8"]; im = {sp.BASE + 4 * i: w for i, w in enumerate(gnu(pro + src))}; s, rows = run(im, 3000, State(sp.BASE))
    C_, trap, _ = sp.spike("\n".join(pro + src) + "\nend: j end\n.org 0x10000\n.space 0x400", len(rows) + 8); ref = [q for q in rows if q["status"] == "supported"]; bad = []
    for c, q in zip(C_, ref):
        n = SIZE.get(q["name"]); ok = c.pc == q["pc"] and c.word == q["instruction"] and (c.value == q["rd_data"] and c.rd == q["rd"] if q["rd_we"] else not c.rd) and (n is None or c.addr == q["ea"]) and (not q["mem_write"] or c.data == q["rs2_data"] % 256 ** n)
        if not ok: bad.append((hex(c.pc), hex(c.word)))
    return len(ref), bad + ([("missing", len(ref), len(C_))] if len(C_) < len(ref) else []), s, rows, C_
if __name__ == "__main__":
    if sys.argv[1:] == ["show"]:
        print("as -march=rv32i -mabi=ilp32; spike --isa=rv32i --priv=m --log-commits"); bad = 0
        for n, src in SRC.items():
            L = [l.split("#")[0].strip() for l in src.splitlines()]; g = gnu([l for l in L if l]); S = [l if n != "B" or i else "lui x1,0x80010" for i, l in enumerate(L)]; k, b, s, rows, C_ = on_spike(S, {27: 0}, 0); rows = [q for q in rows if q["status"] == "supported"]; off = len(rows); bad += len(b)
            print(f"\nProgram {n}: predicted words equal to the assembler: {'PASS' if g == HAND[n] else 'MISMATCH'}; Spike against the reference: {k} instructions, {len(b)} differences"); bad += g != HAND[n]; lab = dict(zip([4 * i for i in range(len(L))], L)); p0 = sp.BASE + 16
            for c, q in zip(C_[4:off], rows[4:]): print(f"  {c.pc - p0:02X}  {c.word:08X}  {lab.get(c.pc - p0, ''):24} {f'x{c.rd} = {c.value:08X}' if c.rd else f'address {c.addr:08X}' if c.addr is not None else ''}")
        sys.exit(bad > 0)
    bad = [n for n in SRC if gnu([q.split("#")[0] for q in SRC[n].splitlines()]) != HAND[n]]; print(f"hand-predicted words of Programs A to C: {sum(map(len, HAND.values()))}, programs with a mismatch: {bad or 'none'}")
    im = 0; T = {n: d[0].splitlines() for n, d in directed().items() if n != "utility"}; T.update({f"seed_{s}": random_program(s)[0] for s in FIVE_SEEDS})
    def image(n):
        src = [q.split("#")[0].strip() for q in T[n]]; own = list(assemble(src).values()); g = gnu(src); d, e = sp.build("\n".join(src), 0); dis = [l for l in sp.run(sp.P + "objdump", "-d", "-M", "no-aliases,numeric", e).splitlines() if ":\t" in l]
        if n in SRC: (ev / f"{n}.s").write_text(SRC[n] + "\n")
        (ev / f"{n}.hex").write_text("".join(f"{w:08x}\n" for w in g)); (ev / f"{n}.dis").write_text("\n".join(l.strip() for l in dis) + "\n"); return n, len(g), own == g
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(image, T))
    wrong = [n for n, _, ok in res if not ok]; print(f"program images: {len(res)} programs, {sum(k for _, k, _ in res)} words, own assembler differs from GNU in: {wrong or 'none'}")
    DATA = sp.BASE + 0x10000
    with ThreadPoolExecutor(6) as ex: Q = list(ex.map(lambda s: on_spike(*random_program(s, DATA), DATA), [*FIVE_SEEDS, *range(SEED, SEED + 55)]))
    b2 = [x for q in Q for x in q[1]]; print(f"random programs on Spike: {len(Q)} programs, {sum(q[0] for q in Q)} instructions, {len(b2)} differences", *b2[:3]); sys.exit(bool(bad or wrong or b2))
