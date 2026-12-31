# %% [markdown]
# # NB9-004 Instruction-to-State Trace
# **Predict:** see CH09/predictions.md. The program stops at the load.
# %%
import sys, csv; sys.path.insert(0, "../model")
from control_oracle import *
m, out = run_program(0); rows = []
for t, w, q in out:
    c = q["control"]; rows.append((f"{q['pc']:02X}", t, q["cls"], f"{q['d1']:X}", f"{q['d2']:X}", f"{q['imm']:X}", f"{q['a']:X}", f"{q['b']:X}", f"x{q['rd']} = {q['wb']:X}" if q["commit"] else "none", f"{q['pc_after']:02X}")); print("  ".join(f"{v:>9}" if i != 1 else f"{v:16}" for i, v in enumerate(rows[-1])))
with open("../../evidence/CH09/nb9_004_trace.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["pc", "instruction", "class", "rs1_data", "rs2_data", "immediate", "alu_a", "alu_b", "register_write", "next_pc"]); c.writerows(rows)
print("final:", {f"x{i}": f"{v:X}" for i, v in sorted(m.f.x.items())}, "PC", f"{m.pc:X}", "x0", m.f.read(0)); assert m.pc == 0x3C and 10 not in m.f.x
# %% [markdown]
# Second lane: the same program on Spike, see evidence/CH09/captures/assembler_spike.png. Only the last instruction differs: Spike executes the load, Chapter 9 defers it.
