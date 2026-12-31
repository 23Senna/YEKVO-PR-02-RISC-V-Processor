# %% [markdown]
# # ISA8-001 to ISA8-005 (model side; assembler and Spike side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from datapath_oracle import *
def run(name, w, cls, pc=0x100, op=0, **regs):
    m = Machine(); m.pc = pc; [m.f.write(1, int(k[1:]), v) for k, v in regs.items()]; c = {**ROUTE[cls], "op": op}; before = dict(m.f.x); r = m.step(w, c)
    print(f"{name:20} {w:08X}  A={A_SOURCE[c['a']]:3} B={B_SOURCE[c['b']]:3} WB={WB_SOURCE[c['wb']] if c['we'] else 'none':4} imm {r['imm']:08X}  A {r['a']:08X}  B {r['b']:08X}  rd value {r['wb'] if c['we'] else 0:08X}  next {r['next']:08X}  registers changed: {sorted(k for k in m.f.x if m.f.x[k] != before.get(k)) or 'none'}"); return r, m.f.x == before
assert run("add x7,x5,x12", 0x00C283B3, "OP", x5=7, x12=11)[0]["wb"] == 18 and run("addi x7,x5,12", 0x00C28393, "OP_IMM", x5=7, x12=11)[0]["wb"] == 19
assert run("lui x10,0x12345", 0x12345537, "LUI")[0]["wb"] == 0x12345000 and run("auipc x10,0x12345", 0x12345517, "AUIPC")[0]["wb"] == 0x12345100
r, _ = run("jal x1,+32", 0x020000EF, "JAL", pc=0x200); assert (r["next"], r["wb"]) == (0x220, 0x204)
r, same = run("beq taken", 0x00C28863, "BRANCH", x5=7, x12=7); assert r["next"] == 0x110 and same; r, same = run("beq not taken", 0x00C28863, "BRANCH", x5=7, x12=11); assert r["next"] == 0x104 and same; print("   bits [11:7] of the branch =", fields(0x00C28863)["rd"], "but no register is written")
# %%
for n, w, k in (("lw x10,12(x5)", 0x00C2A503, "I"), ("sw x12,16(x5)", 0x00C2A823, "S")): print(f"{n:15} {w:08X}  fields {fields(w)}  immediate {immediate(w, k)}  address x5 + imm = {0x1000 + immediate(w, k):08X}")
print("Missing for LW: memory read data, byte and halfword selection, extension, write-back source.\nMissing for SW: write data path from rs2, byte enables, write request.\nMissing for both: alignment rule, request timing. These are inputs for the Chapter 10 HDS, not Chapter 8 behaviour.")
