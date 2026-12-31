# %% [markdown]
# # ISA9-001 to ISA9-005 (model side; assembler and Spike side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from control_oracle import *
def show(t, w, pc=0x100, **regs):
    m = Core(); m.pc = pc; [m.f.write(1, int(k[1:]), v) for k, v in regs.items()]; before = dict(m.f.x); r = m.step(w); f = fields(w)
    print(f"{t}  {w:08X}\n   fields  " + ", ".join(f"{k} {v}" for k, v in f.items()) + f"\n   control " + ", ".join(f"{k} {v}" for k, v in r["control"].items()) + f"\n   immediate {r['imm']:08X}  value {r['wb']:08X}  next {r['next']:08X}  register write {int(r['commit'])}"); return r, m, before
assert show("add x7,x5,x12", 0x00C283B3, x5=7, x12=11)[0]["wb"] == 18 and show("addi x7,x5,12", 0x00C28393, x5=7, x12=11)[0]["wb"] == 19
assert show("lui x10,0x12345", 0x12345537)[0]["wb"] == 0x12345000 and show("auipc x10,0x12345", 0x12345517)[0]["wb"] == 0x12345100
r = show("jal x1,+32", 0x020000EF)[0]; assert (r["next"], r["wb"]) == (0x120, 0x104); r = show("jalr x1,8(x5)", 0x008280E7, x5=0x1001)[0]; assert (r["next"], r["wb"]) == (0x1008, 0x104)
r, m, b = show("beq x5,x12,+16", 0x00C28863, x5=7, x12=7); assert r["next"] == 0x110 and m.f.x == b and r["rd"] == 16
r, m, b = show("lw x10,12(x5)", 0x00C2A503, x5=0x1000); assert r["control"]["deferred"] and m.f.x == b and m.pc == 0x100
print("Chapter 10 must add: memory request, access size, read data and extension, alignment rule, write-back path.")
