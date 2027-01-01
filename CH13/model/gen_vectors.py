"""Expected values for Chapter 13. Architectural values come from the Chapter 11 step model, phases and temporary values from the phase model."""
import csv, random, sys
from pathlib import Path
from phase_model import *
from programs13 import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH13"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); h = lambda v: f"{v or 0:08x}"; r = random.Random(SEED)
# controller: all 8 state codes with all inputs; then a random run with waits
L = []
for s in range(8):
    for i in range(8): m, e, k = i >> 2, i >> 1 & 1, i & 1; n, o = controller(s, m, e, k); L.append(f"{s} {i:03b} {n} {''.join(map(str, o))}\n")
(out / "controller.txt").write_text("".join(L)); s = F; L2 = []
for _ in range(3000): i = r.getrandbits(3); n, o = controller(s, i >> 2, i >> 1 & 1, i & 1); L2.append(f"{i:03b} {s} {''.join(map(str, o))}\n"); s = n
(out / "controller_run.txt").write_text("".join(L2))
# temporary registers: random enables and data
q = [0] * 9; L3 = []
for _ in range(1200):
    e = [int(r.random() < .3) for _ in range(5)]; e[4] = 0 if e[0] else e[4]; d = [r.getrandbits(32) for _ in range(8)]; d[6] &= 1                 # instr pc a b imm exec cond mdr
    if e[4]: q[0] = 0
    if e[0]: q[0:3] = [1, d[0], d[1]]
    if e[1]: q[3:6] = d[2:5]
    if e[2]: q[6:8] = d[5:7]
    if e[3]: q[8] = d[7]
    L3.append(f"{''.join(map(str, e))} {' '.join(map(h, d))} {' '.join(map(h, q))}\n")
(out / "state.txt").write_text("".join(L3))
(out / "gate.txt").write_text("".join(f"{i:04b} {''.join(str(int(b)) for b in gate(i >> 3, i >> 2 & 1, i >> 1 & 1, i & 1))}\n" for i in range(16)))
# programs
onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}; H = {}
def block(name, image, regs, mem, rows, final):
    fin = {a: w for a, w in final.words().items() if w}; t = [f"P {name} {len(image)} {len(mem)} {len(rows)} {len(fin)}"] + [f"{a // 4} {w:08x}" for a, w in image.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{a // 4} {w:08x}" for a, w in mem.items()]; m = None
    for q, cyc in both(image, regs, mem, rows):
        p = "".join(c["phase"] for c in cyc); last = cyc[-1]; H[p] = H.get(p, 0) + 1
        t.append(f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} "
                 f"{p} {h(last['a'])} {h(last['b'])} {int(last['imm'] is not None)} {h(last['imm'])} {int(last['exec'] is not None)} {h(last['exec'])} {last['cond']} {h(last['mdr'])}")
    return "\n".join(t + [f"{a // 4} {w:08x}" for a, w in fin.items()]) + "\n"
def suite(name, progs):
    (out / f"{name}.txt").write_text("".join(block(n, *p) for n, p in progs))
    if name != "bulk":
        with open(ev / f"trace_{name}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(n, i, q) for n, p in progs for i, q in enumerate(p[3]))
    return sum(len(p[3]) for _, p in progs)
T = table(); n1 = {k: suite(k, [(n, T[n]) for n in v]) for k, v in SUITES.items()}
n1["seeds"] = suite("seeds", [(f"seed_{s}", random_case(s)) for s in FIVE_SEEDS]); n1["bulk"] = suite("bulk", [(f"seed_{SEED + i}", random_case(SEED + i)) for i in range(400)])
print(f"seed {SEED}: {len(L)} controller cases, {len(L2)} controller cycles with waits, {len(L3)} register cycles, 16 gate cases; instructions {n1}; schedules {H}; every commit of the phase model equals the step model")
