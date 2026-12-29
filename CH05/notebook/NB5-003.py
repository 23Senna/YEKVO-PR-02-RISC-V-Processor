# %% [markdown]
# # NB5-003 Random State Scoreboard (seed 20261229)
# **Predict:** no mismatch for the correct design. A design that ignores write enable fails soon after initialization.
# %%
import sys, random; sys.path.insert(0, "../model")
from regfile_model import RegFile, SEED
class NoEnable(RegFile):
    def write(self, we, a, d): super().write(1, a, d)
def run(dut, n=1000):
    r = random.Random(SEED); ref = RegFile()
    for i in range(1, 32): ref.write(1, i, i); dut.write(1, i, i)
    for c in range(n):
        we, wa, wd, a, b = r.getrandbits(1), r.randrange(32), r.getrandbits(32), r.randrange(32), r.randrange(32)
        ref.write(we, wa, wd); dut.write(we, wa, wd)
        if ref.read_pair(a, b) != dut.read_pair(a, b): return f"first mismatch: cycle {c}, addresses x{a},x{b}, last write x{wa}={wd:08X} we={we}, expected {ref.read_pair(a,b)}, actual {dut.read_pair(a,b)}"
    return f"no mismatch in {n} cycles"
print("correct:", run(RegFile())); print("write enable ignored:", run(NoEnable())); assert run(RegFile()).startswith("no") and run(NoEnable()).startswith("first")
