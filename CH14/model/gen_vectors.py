"""Expected values for Chapter 14. Results come from the Chapter 11 step model, stage occupancy from the schedule model."""
import csv
from programs14 import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH14"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); h = lambda v: f"{v or 0:08x}"; r = random.Random(SEED)
# pipeline register: reset, enable, valid, payload
q = [0, 0]; L = []
for i in range(3000):
    rst, en, v, p = int(r.random() > .05), int(r.random() < .7), r.getrandbits(1), r.getrandbits(32); q = [0, 0] if not rst else [v, p] if en else q; L.append(f"{rst}{en}{v} {p:08x} {q[0]} {q[1]:08x}\n")
(out / "pipe_reg.txt").write_text("".join(L))
# two boundaries in a row: token numbers only; the testbench derives every field from the token number
a = b = (0, 0); L = []
for t in range(1, 2001): en, v = int(r.random() < .8), int(r.random() < .75); old = a; a, b = ((v, t), old) if en else (a, b); L.append(f"{en} {v} {t} {a[0]} {a[1]} {b[0]} {b[1]}\n")
(out / "bundles.txt").write_text("".join(L))
L = []
for i in range(128):
    v, il, de, am, tm, rf, st = (i >> k & 1 for k in range(6, -1, -1)); ok = int(v and not (il or de or am or tm)); L += [f"{i:07b} {rd:02x} {ok}{int(ok and rf and rd > 0)}{int(ok and st)}\n" for rd in range(32)]
(out / "gate.txt").write_text("".join(L))
# programs
onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}
def block(name, im, regs, mem, pc, rows, occ, final, known=True):
    fin = {x: w for x, w in final.words().items() if w}; t = [f"P {name} {len(im)} {len(mem)} {len(rows)} {len(fin)} {len(occ)} {pc:x}"] + [f"{x // 4} {w:08x}" for x, w in im.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{x // 4} {w:08x}" for x, w in mem.items()]
    for q in rows:
        d = q["decoded"]; c = CLASS.get(d["name"]); u = sources(d) if known else (); im_ = imm_of(q["instruction"]) if known else None; ka, kb = d["rs1"] in u, d["rs2"] in u; res = q["ea"] if c in ("LOAD", "STORE") and known else q["rd_data"] if q["rd_we"] and c != "LOAD" else None
        t.append(f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} "
                 f"{int(ka)} {h(q['rs1_data'] if ka else 0)} {int(kb)} {h(q['rs2_data'] if kb else 0)} {int(im_ is not None)} {h(im_)} {int(res is not None)} {h(res)}")
    return "\n".join(t + [" ".join("-1" if x is None else str(x) for x in o) for o in occ] + [f"{x // 4} {w:08x}" for x, w in fin.items()]) + "\n"
S = inside(); n = {}; idle = total = 0
for k, P in S.items():
    for name, (im, g, m, pc, rows, slots, s) in P.items(): assert not violations(rows, slots), name
    (out / f"{k}.txt").write_text("".join(block(x, im, g, m, pc, rows, occupancy(fetch_list(sl)) + [[None] * 5], s) for x, (im, g, m, pc, rows, sl, s) in P.items())); n[k] = sum(len(p[4]) for p in P.values())
    if k not in ("bulk", "free", "free_idle"):
        with open(ev / f"trace_{k}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(x, i, q) for x, p in P.items() for i, q in enumerate(p[4]))
(out / "outside.txt").write_text("".join(block(x, *p, known=False) for x, p in outside().items()))
(ev / "programs").mkdir(exist_ok=True)
for s in FIVE_SEEDS: src, g = hazard_free_program(s); (ev / f"programs/hazard_free_{s}.s").write_text("# initial registers: " + " ".join(f"x{i}={v:08X}" for i, v in g.items()) + "\n" + "\n".join(src) + "\n")
print(f"seed {SEED}: 3000 register cycles, 2000 bundle cycles, 4096 gate cases; instructions inside the profile {n}, total {sum(n.values())}; {len(OUTSIDE)} programs outside the profile")
