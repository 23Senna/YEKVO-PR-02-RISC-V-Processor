"""Expected values for Chapter 16. Results: step model of Chapter 11. Schedule, sources and authority: authority.py."""
import csv, itertools, sys
from programs16 import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH16"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); h = lambda v: f"{v or 0:08x}"; r = random.Random(SEED + 16)
# redirect qualifier: the set of the only combination that may redirect
L = []
for v, p, o, c in itertools.product((0, 1), repeat=4):
    for _ in range(64): pc, t = r.getrandbits(30) << 2, r.getrandbits(30) << 2; L.append(f"{v}{p}{o}{c} {h(pc)} {h(t)} {int((v, p, o, c) in {(1, 1, 0, 1)})}\n")
(out / "redirect.txt").write_text("".join(L)); nr = len(L)
# kill generator: ages from program order. Stage s holds age 5 - s (IF is the youngest). Removed: every occupied stage younger than the owner
L = []
for occ in itertools.product((0, 1), repeat=5):
    for red, stop in itertools.product((0, 1), repeat=2):
        if red and not occ[2] or stop and not occ[3]: continue
        owner = 2 if stop else 3 if red else None; age = {st: 5 - i for i, st in enumerate(STAGES)}; dead = [int(bool(occ[i]) and owner is not None and age[st] > owner) for i, st in enumerate(STAGES)]; L.append(f"{''.join(map(str, occ))} {red}{stop} {''.join(map(str, dead))}\n")
(out / "kill.txt").write_text("".join(L)); nk = len(L)
# next state: ordered list of rules, the first that holds decides
L = []
for fv, iv, ev_, st, rd, sp in itertools.product((0, 1), repeat=6):
    for _ in range(16):
        pc, tg, own = (r.getrandbits(30) << 2 for _ in range(3)); rules = [(sp, own), (rd, tg), (st, pc), (not fv, pc), (1, u32(pc + 4))]; n = next(x for c, x in rules if c); cut = sp or rd
        L.append(f"{fv}{iv}{ev_}{st}{rd}{sp} {h(pc)} {h(tg)} {h(own)} {h(n)} {int(cut or not st)} {int(bool(fv and not cut))} {int(bool(iv and not st and not cut))} {int(bool(ev_ and not sp))}\n")
(out / "next.txt").write_text("".join(L)); nn = len(L)
onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}
def block(name, im, regs, mem, pc, rows, cyc, final):
    fin = {x: w for x, w in final.words().items() if w}; t = [f"P {name} {len(im)} {len(mem)} {len(rows)} {len(fin)} {len(cyc)} {pc:x}"] + [f"{x // 4} {w:08x}" for x, w in im.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{x // 4} {w:08x}" for x, w in mem.items()]
    for q in rows:
        c = CLASS.get(q["decoded"]["name"]); ka, kb = (x is not None for x in reads(q)); im_ = imm_of(q["instruction"]); res = q["ea"] if c in ("LOAD", "STORE") else q["rd_data"] if q["rd_we"] else None
        t.append(f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} "
                 f"{int(ka)} {h(q['rs1_data'] if ka else 0)} {int(kb)} {h(q['rs2_data'] if kb else 0)} {int(im_ is not None)} {h(im_)} {int(res is not None)} {h(res)}")
    return "\n".join(t + cyc + [f"{x // 4} {w:08x}" for x, w in fin.items()]) + "\n"
n = {}; cy = 0
for k, P in suites16().items():
    T = []
    for x, (im, g, m, pc, rows, gaps, s) in P.items(): w = [line16(c) for c in simulate16(im, rows, gaps)]; cy += len(w); T.append(block(x, im, g, m, pc, rows, w, s))
    (out / f"{k}.txt").write_text("".join(T)); n[k] = sum(len(p[4]) for p in P.values())
    if k in ("golden", "isa", "boundary", "campaign", "cases"):
        with open(ev / f"trace_{k}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(x, i, q) for x, p in P.items() for i, q in enumerate(p[4]))
(ev / "programs").mkdir(exist_ok=True)
for s in FIVE_SEEDS: src, g, m = flow_program(s); (ev / f"programs/flow_{s}.s").write_text("# initial registers: " + " ".join(f"x{i}={v:08X}" for i, v in g.items()) + "\n# initial memory: " + " ".join(f"{a:X}={v:X}" for a, v in m.items()) + "\n" + "\n".join(src) + "\n")
print(f"seed {SEED}: {nr} redirect, {nk} kill, {nn} next-state cases; instructions {n}, total {sum(n.values())} in {cy} cycles")
