# %% [markdown]
# # NB11-003 Program-Level Reference Runner
# Programs A to C and the small data task of section 11.1.2, executed in the reference model.
# %%
import sys, csv; sys.path.insert(0, "../model")
from step_model import *; import programs as pg
D = pg.directed(); out = []
def show(n):
    s, rows = pg.execute(*D[n]); print(f"Program {n}")
    for i, q in enumerate(rows):
        e = f"x{q['rd']} = {q['rd_data']:08X}" if q["rd_we"] else ""; e += f" read {q['mem_addr']:08X}" if q["mem_read"] else f" write {q['mem_addr']:08X} {q['mem_wstrb']:04b} {q['mem_wdata']:08X}" if q["mem_write"] else ""
        t = text(q["instruction"]); out.append((n, i, f"{q['pc']:08X}", f"{q['instruction']:08X}", t, e.strip() or "-", f"{q['next_pc']:08X}")); print(f"  {i:2} {q['pc']:08X} {q['instruction']:08X} {t:20} {e.strip():36} next {q['next_pc']:08X}")
    return s, rows
s, r = show("A"); assert s.x[1:6] == [5, 7, 12, 7, 0]
s, r = show("B"); assert [s.b[0x40 + i] for i in range(4)] == [0x44, 0x33, 0x22, 0x11] and s.x[3:7] == [0x44, 0x11, 0x1122, 0x11223344]; print("  bytes 40 to 43:", *[f"{s.b[0x40 + i]:02X}" for i in range(4)])
s, r = show("C"); assert [q["taken"] for q in r if q["taken"] is not None] == [True, True, False] and s.x[5] == 0x10 and s.x[6] == 0x66 and s.x[7] == 7
s, r = show("utility"); assert s.load(0x2004, 4) == 231 and s.pc == 0x100C; print("  memory 2004 =", s.load(0x2004, 4))
with open("../../evidence/CH11/nb11_003_programs.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["program", "step", "pc", "word", "instruction", "commit", "next_pc"]); c.writerows(out)
print("all final states and intermediate values match the predictions")
