# %% [markdown]
# # ISA11-001 to ISA11-005 (model side; assembler and Spike side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from step_model import *; import programs as pg
D = pg.directed()
def bits(w): return f"{w >> 25:07b} {w >> 20 & 31:05b} {w >> 15 & 31:05b} {w >> 12 & 7:03b} {w >> 7 & 31:05b} {w & 127:07b}"
print("ISA11-001 manual decode"); print("  002081B3", bits(0x002081B3), "-> funct7 0, rs2 2, rs1 1, funct3 0, rd 3, opcode 33: add x3,x1,x2"); print("  00500093", bits(0x00500093), "-> immediate 5, rs1 0, funct3 0, rd 1, opcode 13: addi x1,x0,5"); assert text(0x002081B3) == "add x3,x1,x2" and text(0x00500093) == "addi x1,x0,5"
s, r = pg.execute(*D["B"]); print("ISA11-002 bytes before 00 00 00 00, after", *[f"{s.b[0x40 + i]:02X}" for i in range(4)], "| last row: read", r[-1]["mem_read"], "register commit", r[-1]["rd_we"])
s, r = pg.execute(*D["C"]); print("ISA11-003 PC history", *[f"{q['pc']:02X}" for q in r], "| x5 =", hex(s.x[5]), "| 10 visited:", 0x10 in [q["pc"] for q in r]); assert 0x10 not in [q["pc"] for q in r]
for n in pg.STOPS:
    src, g, m, x, t = D[n]; s0, r0 = pg.execute(src, g, m, 0, t); before = (list(s0.x), s0.words(), s0.pc); s, r = pg.execute(*D[n]); q = r[-1]; same = (list(s.x), s.words(), s.pc) == before; assert same and q["next_pc"] == q["pc"]
    print(f"ISA11-00{4 if q['status'] in ('deferred', 'illegal') else 5} {n:18} {q['instruction']:08X} {text(q['instruction']):18} {q['status']:18} address or target {q['ea'] if q['ea'] is not None else q.get('target', 0):08X}  state unchanged: {same}")
