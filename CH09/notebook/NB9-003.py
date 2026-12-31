# %% [markdown]
# # NB9-003 Mutation Explorer
# **Predict:** every defect has a small instruction and state that shows it.
# %%
import sys, csv; sys.path.insert(0, "../model")
import control_oracle as o
from control_oracle import *
clean = o.decode
def broken(name):
    def f(w):
        c = dict(clean(w)); k = NAME.get(fields(w)["opcode"])
        if name == "OP-IMM selects rs2" and k == "OP_IMM": c["b_sel"] = 0
        if name == "LUI selects the ALU result" and k == "LUI": c["wb_sel"] = 0
        if name == "AUIPC selects rs1" and k == "AUIPC": c["a_sel"] = 0
        if name == "JAL writes the target" and k == "JAL": c.update(wb_sel=0, a_sel=1, b_sel=1)
        if name == "BRANCH writes a register" and k == "BRANCH" and c["supported"]: c["rf_we"] = 1
        if name == "JALR accepts any funct3" and k == "JALR": c = clean(w & ~0x7000)
        if name == "LOAD classified as illegal" and k == "LOAD": c.update(deferred=0, illegal=1)
        if name == "Unknown opcode classified as deferred" and k is None: c.update(deferred=1, illegal=0)
        if name == "ALU ADD code renumbered" and c["supported"] and k in ("OP", "OP_IMM", "AUIPC") and c["alu_op"] == 0: c["alu_op"] = 1
        return c
    return f
S = [("addi x1,x0,1", enc_i(1, 0, 0, 1)), ("lui x1,1", enc_u(1, 1)), ("auipc x1,0", enc_u(0, 1, 0x17)), ("jal x1,+8", enc_j(8, 1)), ("beq x0,x0,+8 (bits 11:7 = 8)", enc_b(8, 0, 0, 0)), ("jalr funct3 001", enc_i(0, 0, 1, 1, FAMILY["JALR"])), ("lw x1,0(x0)", enc_i(0, 0, 2, 1, FAMILY["LOAD"])), ("opcode 0001011", 0x0B)]
def state(w, dec):
    o.decode = dec; m = Core(); m.pc = 0x100; [m.f.write(1, i, 0) for i in range(1, 32)]; r = m.step(w); o.decode = clean; return dict(m.f.x), m.pc
rows = []
for d in ("OP-IMM selects rs2", "LUI selects the ALU result", "AUIPC selects rs1", "JAL writes the target", "BRANCH writes a register", "JALR accepts any funct3", "LOAD classified as illegal", "Unknown opcode classified as deferred", "ALU ADD code renumbered"):
    b = broken(d); n, w = next((n, w) for n, w in S if b(w) != clean(w)); g, x = clean(w), b(w); f = next(k for k in FIELDS if g[k] != x[k]); (r0, p0), (r1, p1) = state(w, clean), state(w, b); q = [f"x{i}: {r0[i]:X} -> {r1[i]:X}" for i in r0 if r0[i] != r1[i]] + ([f"PC: {p0:X} -> {p1:X}"] if p0 != p1 else [])
    rows.append((d, n, f"{f}: {g[f]} -> {x[f]}", "; ".join(q) or "status only", "FAIL", "PASS" if state(w, clean) == (r0, p0) else "FAIL")); print(" | ".join(rows[-1]))
with open("../../evidence/CH09/nb9_003_mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["defect", "instruction", "first_wrong_field", "state_effect", "with_defect", "repaired"]); c.writerows(rows)
