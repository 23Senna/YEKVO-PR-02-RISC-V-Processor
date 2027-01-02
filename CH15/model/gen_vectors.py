"""Expected values for Chapter 15. Results: step model of Chapter 11. Sources, stall and stages: availability.py."""
import csv, itertools
from programs15 import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH15"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); h = lambda v: f"{v or 0:08x}"; r = random.Random(SEED + 15)
# which fields are read: table written from the instruction formats
U = {0x33: 3, 0x23: 3, 0x63: 3, 0x13: 2, 0x03: 2, 0x67: 2}; (out / "source_use.txt").write_text("".join(f"{o:02x} {s} {U.get(o, 0) if s else 0:02b}\n" for o in range(128) for s in (0, 1)))
# comparator, all 16,384 combinations: first a set of possible producers, then membership
L = []
for use, rs, v, p, w, rd in itertools.product((0, 1), range(32), (0, 1), (0, 1), (0, 1), range(32)): may = {rd} - {0} if v + p + w == 3 else set(); L.append(f"{use}{v}{p}{w} {rs:02x} {rd:02x} {int(use == 1 and rs in may)}\n")
(out / "compare.txt").write_text("".join(L))
# forwarding: list of producers from young to old; the first legal writer of rs decides
L = []; pool = (0, 1, 2, 30, 31)
def pick(rs, use, ex, wb):
    for code, (v, p, w, ready, rd) in ((2, ex), (1, wb)):
        if use and rs and v and p and w and rd == rs: return code if ready else 0
    return 0
flags = list(itertools.product((0, 1), repeat=4))
for (v1, p1, w1, k1), (v2, p2, w2, _) in itertools.product(flags, flags):
    for _ in range(40):
        a, b, d1, d2 = (r.choice(pool) for _ in range(4)); ua, ub = (int(r.random() < .8) for _ in "ab"); x = [r.getrandbits(32) for _ in range(4)]; e, m = (v1, p1, w1, k1, d1), (v2, p2, w2, 1, d2); s = [pick(a, ua, e, m), pick(b, ub, e, m)]
        L.append(f"{ua}{ub} {a:02x} {b:02x} {v1}{p1}{w1}{k1} {d1:02x} {v2}{p2}{w2} {d2:02x} {h(x[0])} {h(x[1])} {h(x[2])} {h(x[3])} {s[0]:02b} {s[1]:02b} {h({2: x[3], 1: x[2], 0: x[0]}[s[0]])} {h({2: x[3], 1: x[2], 0: x[1]}[s[1]])}\n")
(out / "forward.txt").write_text("".join(L)); nf = len(L)
# stall: all flags with five register numbers each
L = []
for iv, u1, u2, ev_, ld in itertools.product((0, 1), repeat=5):
    for a, b, d in itertools.product(pool, repeat=3): need = {x for x, u in ((a, u1), (b, u2)) if u} - {0}; s = int(iv and ev_ and ld and d in need); L.append(f"{iv}{u1}{u2}{ev_}{ld} {a:02x} {b:02x} {d:02x} {s}{1 - s}{1 - s}{int(iv and not s)}\n")
(out / "stall.txt").write_text("".join(L)); nst = len(L)
# store to load, byte by byte
L = []
for i in range(4000):
    a = r.getrandbits(30); b = a if r.random() < .6 else a ^ (1 << r.randrange(30)); rd, wr, st = int(r.random() < .85), int(r.random() < .85), r.getrandbits(4); m, d = r.getrandbits(32), r.getrandbits(32); hit = rd and wr and a == b
    by = [(d if hit and st >> k & 1 else m) >> 8 * k & 255 for k in range(4)]; L.append(f"{rd}{wr} {a:08x} {b:08x} {st:04b} {h(m)} {h(d)} {int(hit)} {h(sum(v << 8 * k for k, v in enumerate(by)))}\n")
(out / "store_forward.txt").write_text("".join(L))
# programs
onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}
def block(name, im, regs, mem, pc, rows, cyc, final, known=True):
    fin = {x: w for x, w in final.words().items() if w}; t = [f"P {name} {len(im)} {len(mem)} {len(rows)} {len(fin)} {len(cyc)} {pc:x}"] + [f"{x // 4} {w:08x}" for x, w in im.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{x // 4} {w:08x}" for x, w in mem.items()]
    for q in rows:
        d = q["decoded"]; c = CLASS.get(d["name"]); ka, kb = (x is not None for x in reads(q)) if known else (0, 0); im_ = imm_of(q["instruction"]) if known else None; res = q["ea"] if c in ("LOAD", "STORE") and known else q["rd_data"] if q["rd_we"] and c != "LOAD" else None
        t.append(f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} "
                 f"{int(ka)} {h(q['rs1_data'] if ka else 0)} {int(kb)} {h(q['rs2_data'] if kb else 0)} {int(im_ is not None)} {h(im_)} {int(res is not None)} {h(res)}")
    return "\n".join(t + cyc + [f"{x // 4} {w:08x}" for x, w in fin.items()]) + "\n"
S = inside(); n = {}; cy = 0
for k, P in S.items():
    T = []
    for x, (im, g, m, pc, rows, sl, s) in P.items(): w = [line(c) for c in simulate(rows, sl)]; cy += len(w); T.append(block(x, im, g, m, pc, rows, w, s))
    (out / f"{k}.txt").write_text("".join(T)); n[k] = sum(len(p[4]) for p in P.values())
    if k in ("golden", "isa", "boundary", "campaign"):
        with open(ev / f"trace_{k}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(x, i, q) for x, p in P.items() for i, q in enumerate(p[4]))
code = lambda L, g: " ".join("-1" if x is None else str(x) for x in L) + f" {g['stall']} {g['fwd_a']} {g['fwd_b']} {g['wb_a']} {g['wb_b']} {g['store']}"
(out / "outside.txt").write_text("".join(block(x, im, g, m, pc, rows, [code(*c) for c in log], s, False) for x, (im, g, m, pc, rows, log, s) in outside().items()))
(ev / "programs").mkdir(exist_ok=True)
for s in FIVE_SEEDS: src, g, m = dependent_program(s); (ev / f"programs/dependent_{s}.s").write_text("# initial registers: " + " ".join(f"x{i}={v:08X}" for i, v in g.items()) + "\n# initial memory: " + " ".join(f"{a:X}={v:X}" for a, v in m.items()) + "\n" + "\n".join(src) + "\n")
print(f"seed {SEED}: 256 source-use, 16384 comparator, {nf} forwarding, {nst} stall, 4000 store-to-load cases; instructions {n}, total {sum(n.values())} in {cy} cycles; {len(OUTSIDE)} control-hazard programs")
