# %% [markdown]
# # ISA17-001 First Complete Processor Program
# Golden program from reset to the final store. Predictions: `CH17/predictions.md`. Run after `run.py CH17`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs17 import *
ev = "../../evidence/CH17/"; rd = lambda n: list(csv.DictReader(open(ev + n))); im, regs, mem, pc, rows, n, (x, words) = suites17()["golden"]["golden"]
print("Predicted: x5 = 17, x6 = 10, x7 = 12, x8 = 0, memory[0] = 12"); print(f"Oracle:    x5 = {x[5]}, x6 = {x[6]}, x7 = {x[7]}, x8 = {x[8]}, memory[0] = {words[0]}"); assert (x[5], x[6], x[7], x[8], words[0]) == (17, 10, 12, 0, 12)
# %%
for q in rd("isa17_001_cycles.csv"): print(f"{q['cycle']:>2}", *(f"{q[a]:14}" for a in ("IF", "ID", "EX", "MEM", "WB")), q["event"])
# %%
C = rd("isa17_001_commits.csv"); print(*(f"{q['commit']}  {q['pc']}  {q['instruction']:16} {q['effect']:18} {q['expected']}" for q in C), sep="\n"); assert all(q["expected"] == "equal" for q in C) and [q["pc"] for q in C] == ["00", "04", "08", "0C", "10", "1C", "20", "24"]
# %% [markdown]
# No commit at 14 and 18: the two instructions after the branch are removed in cycle 7.
