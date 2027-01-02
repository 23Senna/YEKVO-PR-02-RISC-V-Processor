"""Expected values for Chapter 17 and the memory images of the golden program. Results: step model of Chapter 11. Schedule, sources, authority and requests: integration.py."""
import csv, hashlib
from programs17 import *
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH17"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); h = lambda v: f"{v or 0:08x}"; onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}
def block(name, im, regs, mem, pc, rows, n, final):
    cyc = [line17(c) for c in simulate17(im, rows, n)]; fin = {x: w for x, w in final.items() if w}; t = [f"P {name} {len(im)} {len(mem)} {len(rows)} {n} {len(fin)} {len(cyc)} {pc:x}"] + [f"{x // 4} {w:08x}" for x, w in im.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{x // 4} {w:08x}" for x, w in mem.items()]
    for q in rows:
        c = CLASS.get(q["decoded"]["name"]); ka, kb = (x is not None for x in reads(q)); im_ = imm_of(q["instruction"]); res = q["ea"] if c in ("LOAD", "STORE") else q["rd_data"] if q["rd_we"] else None
        t.append(f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} {int(ka)} {h(q['rs1_data'] if ka else 0)} {int(kb)} {h(q['rs2_data'] if kb else 0)} {int(im_ is not None)} {h(im_)} {int(res is not None)} {h(res)}")
    return "\n".join(t + cyc + [f"{x // 4} {w:08x}" for x, w in fin.items()]) + "\n", len(cyc)
n = {}; cy = 0
for k, P in suites17().items():
    T = []
    for x, (im, g, m, pc, rows, c, end) in P.items(): b, y = block(x, im, g, m, pc, rows, c, end[1]); T.append(b); cy += y
    (out / f"{k}.txt").write_text("".join(T)); n[k] = sum(p[5] for p in P.values())
    if k in ("golden", "directed", "chain", "campaign"):
        with open(ev / f"trace_{k}_ref.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(SCHEMA); c.writerows(row_text(x, i, q) for x, p in P.items() for i, q in enumerate(p[4][:p[5]]))
im = assemble(GOLDEN17); hexa = "".join(f"{w:08x}\n" for w in im.values()); (root / "CH17/programs").mkdir(exist_ok=True)
src = "# Golden program of Chapter 17. Registers and data memory start with 0.\n.globl _start\n_start:\n    addi x2, x0, 10\n    addi x3, x0, 7\n    add  x5, x2, x3\n    sub  x6, x5, x3\n    beq  x6, x2, target\n    addi x7, x0, 99      # wrong path\n    addi x8, x0, 88      # wrong path\ntarget:\n    addi x7, x0, 12\n    sw   x7, 0(x0)\n"
for name, text_ in (("golden.s", src), ("golden.hex", hexa)): (root / "CH17/programs" / name).write_text(text_, newline="\n")
print(f"seed {SEED}: instructions with the final stop {n}, total {sum(n.values())} in {cy} cycles; golden.hex sha256 {hashlib.sha256(hexa.encode()).hexdigest()[:16]}")
