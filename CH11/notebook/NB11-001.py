# %% [markdown]
# # NB11-001 Architectural State-Step Table
# State = PC, x0 to x31, bytes of memory. The expected values below are written by hand before the model runs.
# %%
import sys, csv; sys.path.insert(0, "../model")
from step_model import *
R0 = {1: 0x40, 2: 7, 4: 0xFFFFFFFF}; M0 = {0x40: 0x80FF7F01}
# instruction, class, expected status, next PC, rd commit, memory event (all by hand; PC starts at 0x100)
CASES = [("add x3,x1,x2", "OP", "supported", 0x104, (3, 0x47), None), ("addi x3,x2,-8", "OP-IMM", "supported", 0x104, (3, 0xFFFFFFFF), None), ("lui x3,0x12345", "LUI", "supported", 0x104, (3, 0x12345000), None), ("auipc x3,0x1", "AUIPC", "supported", 0x104, (3, 0x1100), None),
         ("beq x1,x1,.+16", "BRANCH taken", "supported", 0x110, None, None), ("bltu x4,x2,.+16", "BRANCH not taken", "supported", 0x104, None, None), ("jal x5,.-32", "JAL", "supported", 0xE0, (5, 0x104), None), ("jalr x5,5(x1)", "JALR", "supported", 0x44, (5, 0x104), None),
         ("lb x3,2(x1)", "LOAD", "supported", 0x104, (3, 0xFFFFFFFF), "read 00000040"), ("lw x0,0(x1)", "LOAD to x0", "supported", 0x104, None, "read 00000040"), ("sh x2,2(x1)", "STORE", "supported", 0x104, None, "write 00000040 1100 00070000"),
         ("ecall", "deferred", "deferred", 0x100, None, None), (".word 0xFFFFFFFF", "illegal", "illegal", 0x100, None, None), ("lw x3,1(x1)", "misaligned data", "access_misaligned", 0x100, None, None), ("jal x3,.+6", "misaligned target", "target_misaligned", 0x100, None, None)]
rows = []
for src, cls, st, nxt, rd, mem in CASES:
    s = State(0x100, R0, M0); before = (list(s.x), s.words()); r = step(s, assemble([src])[0]); ev = f"read {r['mem_addr']:08X}" if r["mem_read"] else f"write {r['mem_addr']:08X} {r['mem_wstrb']:04b} {r['mem_wdata']:08X}" if r["mem_write"] else None
    got = (r["status"], r["next_pc"], (r["rd"], r["rd_data"]) if r["rd_we"] else None, ev); ok = got == (st, nxt, rd, mem) and s.x[0] == 0 and s.pc == nxt; assert ok, (src, got)
    if st != "supported": assert (list(s.x), s.words()) == before
    rows.append((src, cls, st, f"{nxt:08X}", f"x{rd[0]} = {rd[1]:08X}" if rd else "-", mem or "-", "PASS")); print(f"{src:18}{cls:18}{st:19}next PC {nxt:08X}  {rows[-1][4]:15}{mem or '-':30}PASS")
with open("../../evidence/CH11/nb11_001_state_steps.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["instruction", "class", "status", "next_pc", "rd_commit", "memory_event", "result"]); c.writerows(rows)
print(len(rows), "cases; x0 = 0 in every row; the four unhandled cases change nothing")
