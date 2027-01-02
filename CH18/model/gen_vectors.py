"""Expected values for Chapter 18: whole SoC (soc_model.py), decoder (address_oracle.py) and RAM words (bytes in Python)."""
import random
from programs18 import *
SEED = 20270101
root = Path(__file__).resolve().parents[2]; ev = root / "evidence/CH18"; out = ev / "vectors"; out.mkdir(parents=True, exist_ok=True); onehot = {n: f"{16 >> i:05b}" for i, n in enumerate(STATUS)}; OWN = {None: 3, "RAM": 1, "UART": 2}
def block(name, im, regs, ram, div):
    rows, u, s = run_soc(im, regs, ram, div); last = max(rows[-1]["cycle"] + 1, u.frames[-1][0] + 10 * div + 2 if u.frames else 0) + 2; fin = {a: w for a, w in s.words().items() if w}; h = lambda v: f"{v or 0:x}"
    t = [f"P {name} {len(im)} {len(ram)} {len(rows)} {len(u.frames)} {len(fin)} {last} {div}"] + [f"{a // 4} {w:x}" for a, w in im.items()] + [" ".join(h(u32(regs.get(i, 0))) for i in range(1, 32))] + [f"{(a - RAM) // 4} {w:x}" for a, w in ram.items()]
    t += [f"{h(q['pc'])} {h(q['instruction'])} {onehot[q['status']]} {h(q['next_pc'])} {q['rd_we']} {q['rd']:x} {h(q['rd_data'])} {q['mem_read']} {q['mem_write']} {h(q['mem_addr'])} {q['mem_wstrb']:04b} {h(q['mem_wdata'])} {OWN[q['owner'][0]] if q['mem_read'] or q['mem_write'] else 0} {q['cycle']}" for q in rows]
    return "\n".join(t + [f"{c} {b:x}" for c, b in u.frames] + [f"{(a - RAM) // 4} {w:x}" for a, w in fin.items()]) + "\n", len(rows), last, rows
n = [0, 0]
for k, D in suites18().items():
    T = []
    for x, e in D.items(): b, r, c, rows = block(x, *e); T.append(b); n[0] += r; n[1] += c
    (out / f"{k}.txt").write_text("".join(T))
(out / "boot.hex").write_text(HEX.read_text()); (out / "message.txt").write_text("".join(f"{b:02x}\n" for b in MESSAGE))
# MODEL18-001: first and last addresses of every region and their neighbours, single-bit changes, random addresses
r = random.Random(SEED); A = {}
for name, b, s in MAP:
    for a in (b, b + 1, b + 3, b + s - 4, b + s - 1): A.setdefault(a, "region edge, inside")
    for a in (b - 4, b - 1, b + s, b + s + 3): A.setdefault(a % (1 << 32), "region edge, outside")
    for i in range(32): A.setdefault(b ^ 1 << i, "one address bit changed")
for a in (0xFFFFFFFC, 0x7FFFFFFC, 0x80000000): A.setdefault(a, "far address")
for _ in range(2000): A.setdefault(r.getrandbits(32), "random")
for name, b, s in MAP[1:]:
    for _ in range(300): A.setdefault(b + r.randrange(s), "random inside")
L = [(a, c, q) for a, c in A.items() for q in (1, 0)]; (out / "decode.txt").write_text("".join(f"{a:08x} {q} {int(q and data_owner(a) == 'RAM')} {int(q and data_owner(a) == 'UART')} {int(q and data_owner(a) is None)}\n" for a, c, q in L))
import csv
with open(ev / "address_cases.csv", "w", newline="") as f:
    c = csv.writer(f, lineterminator="\n"); c.writerow(["address", "case", "region", "data_owner"]); c.writerows((f"{a:08X}", k, region(a) or "none", data_owner(a) or "none") for a, k in A.items() if "random" not in k)
# RTL18-001: every byte enable, selected and not selected, then random operations. Expected words from single bytes.
B = [bytearray(r.randbytes(4)) for _ in range(256)]; t = [f"{int.from_bytes(b, 'little'):08x}" for b in B]; ops = [(1, 1, i, be) for be in range(16) for i in (0, 255)] + [(s_, w, 7, 15) for s_ in (0, 1) for w in (0, 1)] + [(int(r.random() < .8), int(r.random() < .7), r.choice((r.randrange(256), 3)), r.randrange(16)) for _ in range(3000)]; rows = []
for s_, w, i, be in ops:
    d = r.randbytes(4); old = bytes(B[i])
    if s_ and w: B[i] = bytearray(d[j] if be >> j & 1 else old[j] for j in range(4))
    t.append(f"{s_} {w} {i} {be:04b} {int.from_bytes(d, 'little'):08x} {int.from_bytes(old, 'little'):08x} {int.from_bytes(B[i], 'little'):08x}")
(out / "ram.txt").write_text("\n".join(t) + "\n"); print(f"seed {SEED}: {n[0]} instructions in {n[1]} cycles, {len(L)} decoder cases, {len(ops)} RAM operations")
