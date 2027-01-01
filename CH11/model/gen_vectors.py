"""Reference traces and test vectors for Chapter 11."""
import csv
from pathlib import Path
from compose_model import *
from programs import *
from step_model import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH11"; out = ev / "vectors"; (ev / "programs").mkdir(parents=True, exist_ok=True); out.mkdir(exist_ok=True)
onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}
# block vectors
L = []
for ch9, mem in [("supported", None), ("deferred", None), ("illegal", None), ("deferred", "legal"), ("deferred", "bad")]:
    for acc in ((0, 1) if mem == "legal" else (0,)):
        for tgt in (0, 1):
            for bad in (0, 1):
                i = [ch9 == "supported", ch9 == "deferred", ch9 == "illegal", mem is not None, mem == "legal", mem == "bad", acc, tgt, bad]; L.append("".join(str(int(b)) for b in i) + " " + onehot[final_status(ch9, mem, acc, tgt, bad)] + "\n")
(out / "status.txt").write_text("".join(L)); r = random.Random(SEED); L2 = []
for i in range(1024):
    b = [i >> k & 1 for k in range(6, -1, -1)]; lw, ld = r.getrandbits(32), r.getrandbits(32); a, w, v = commit(b[0], b[1:5], b[5], b[6], lw, ld); L2.append("%s %08x %08x %d %d %08x\n" % ("".join(map(str, b)), lw, ld, a, w, v))
(out / "commit.txt").write_text("".join(L2))
# programs
def block(name, image, regs, mem, rows, final):
    t = [f"P {name} {len(image)} {len(mem)} {len(rows)} {len(final)}"] + [f"{a // 4} {w:08x}" for a, w in image.items()] + [" ".join(f"{u32(regs.get(i, 0)):08x}" for i in range(1, 32))] + [f"{a // 4} {w:08x}" for a, w in mem.items()]
    for q in rows: t.append(f"{q['pc']:08x} {q['instruction']:08x} {onehot[q['status']]} {q['next_pc']:08x} {q['rd_we']} {q['rd']:x} {q['rd_data']:08x} {q['mem_read']} {q['mem_write']} {q['mem_addr']:08x} {q['mem_wstrb']:04b} {q['mem_wdata']:08x}")
    return "\n".join(t + [f"{a // 4} {w:08x}" for a, w in final.items()]) + "\n"
def suite(name, progs, keep=True):
    """progs: (program name, image, registers, memory, rows, final state)"""
    (out / f"{name}.txt").write_text("".join(block(n, im, g, m, q, {a: w for a, w in s.words().items() if w}) for n, im, g, m, q, s in progs))
    if keep:
        with open(ev / f"trace_{name}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(n, i, q) for n, _, _, _, rows, _ in progs for i, q in enumerate(rows))
    return sum(len(p[4]) for p in progs)
D = directed(); P = {}
for n, (src, g, m, extra, term) in D.items(): s, rows = execute(src, g, m, extra, term); P[n] = (n, assemble(src), g, m, rows, s)
n1 = {k: suite(k, [P[n] for n in v]) for k, v in dict(smoke=["A", "utility"], directed=["A", "B", "C"], boundary=["boundary", "reset"], stops=list(STOPS), campaign=["A", "B", "C", "ecall", "illegal_funct7", "illegal_opcode", "misaligned_load", "misaligned_store", "misaligned_jal", "reset"]).items()}
def rnd(seed):
    src, g = random_program(seed); im = assemble(src); s, rows = run(im, 1000, State(0, g)); assert rows[-1]["status"] == "deferred" and all(q["status"] == "supported" for q in rows[:-1]), f"unexpected stop, seed {seed}"; return f"seed_{seed}", im, g, {}, rows, s
five = [rnd(s) for s in FIVE_SEEDS]; bulk = [rnd(SEED + i) for i in range(400)]
n1["seeds"] = suite("seeds", five); n1["bulk"] = suite("bulk", bulk, keep=False)
for s in FIVE_SEEDS: src, g = random_program(s); (ev / f"programs/seed_{s}.s").write_text("# initial registers: " + " ".join(f"x{i}={v:08X}" for i, v in g.items()) + "\n" + "\n".join(src) + "\n")
with open(ev / "seed_manifest.csv", "w", newline="") as f:
    c = csv.writer(f, lineterminator="\n"); c.writerow(["seed", "instructions", "trace_rows", "loads", "stores", "redirects"]); c.writerows((n[5:], len(im), len(q), sum(x["mem_read"] for x in q), sum(x["mem_write"] for x in q), sum(x["status"] == "supported" and x["next_pc"] != u32(x["pc"] + 4) for x in q)) for n, im, _, _, q, _ in five)
print(f"seed {SEED}: {len(L)} status cases, {len(L2)} commit cases; programs: {len(D)} directed, 5 recorded seeds, {len(bulk)} more random programs; trace rows", n1)
