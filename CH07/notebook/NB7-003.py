# %% [markdown]
# # NB7-003 Control-Flow Oracle
# **Predict:** see CH07/predictions.md. Unit tests: CH07/model/test_control_flow_model.py.
# %%
import sys; sys.path.insert(0, "../model")
from control_flow_model import *
T = [("BEQ taken, -8", 0x100, 7, 7, -8, 0, {"branch"}), ("BEQ not taken, -8", 0x100, 7, 8, -8, 0, {"branch"}), ("BNE taken, +16", 0x100, 7, 8, 16, 1, {"branch"}), ("JAL +32", 0x200, 0, 0, 32, 0, {"jal"}), ("JALR 0x1001 + 4", 0x300, 0x1001, 0, 4, 0, {"jalr"}),
     ("JAL +6", 0x4C, 0, 0, 6, 0, {"jal"}), ("Branch funct3 010", 0x100, 7, 7, 8, 2, {"branch"}), ("JALR funct3 001", 0x100, 64, 0, 0, 1, {"jalr"}), ("JAL and branch", 0x100, 7, 7, 8, 0, {"jal", "branch"})]
print("case                 next      link      taken redirect misaligned illegal")
for n, pc, a, b, i, f, c in T: r = transition(pc, a, b, i % M, f, c); print(f"{n:20} {r['next']:08X}  {r['link']:08X}  {r['taken']:d}     {r['redirect']:d}        {r['misaligned']:d}          {r['illegal']:d}"); assert r["link"] == pc + 4 and not (r["illegal"] and r["redirect"])
import subprocess; print(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "../model"], capture_output=True, text=True).stdout.splitlines()[-1])
