# %% [markdown]
# # ISA7-001 to ISA7-005 (model side; assembler and Spike side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from control_flow_model import *
def show(name, pc, w, **x):
    reg = [0] * 32
    for k, v in x.items(): reg[int(k[1:])] = v
    r = execute(pc, w, reg); print(f"{name:26} word {w:08X}  immediate {r['imm']:08X}  pc {pc:08X}  next {r['next']:08X}  link {r['link']:08X}  taken {r['taken']:d}  misaligned {r['misaligned']:d}"); return r
assert show("bne x5,x6,-8 (taken)", 0x108, enc_b(-8, 6, 5, 1), x5=1)["next"] == 0x100 and show("bne x5,x6,-8 (not taken)", 0x108, enc_b(-8, 6, 5, 1))["next"] == 0x10C
assert show("blt x10,x11,+16", 0x100, enc_b(16, 11, 10, 4), x10=M - 1, x11=1)["next"] == 0x110 and show("bltu x10,x11,+16", 0x100, enc_b(16, 11, 10, 6), x10=M - 1, x11=1)["next"] == 0x104
r = show("jal x1,+32", 0x200, enc_j(32, 1)); assert (r["next"], r["link"]) == (0x220, 0x204)
r = show("jalr x0,4(x1)", 0x300, enc_i(4, 1, 0, 0, FAMILY["JALR"]), x1=0x1001); print("   raw sum", hex(0x1001 + 4), "-> bit 0 cleared", hex(r["next"])); assert r["next"] == 0x1004
r = show("jal x0,+6", 0x4C, enc_j(6, 0)); assert r["misaligned"] and r["after"] == 0x4C; print("   evidence only: no mepc, mcause or trap state exists in this chapter")
