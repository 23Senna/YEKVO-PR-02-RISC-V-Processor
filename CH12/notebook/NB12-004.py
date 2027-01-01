# %% [markdown]
# # NB12-004 Contradiction Detector
# **Predict:** 16 pairs disagree about the reset address. Nobody disagrees about the strobe width.
# %%
import sys; sys.path.insert(0, "../model")
from conflicts import *; C = extract(Path("../lab_pack").glob("*.txt"))
for c in C: print(c["claim"], c["file"], "revision", c["revision"], "line", c["line"], c["text"], "=", c["value"])
K = conflicts(C); print(len(K), "conflicts:", {k["claim"] for k in K}); assert len(K) == 16 and {k["claim"] for k in K} == {"reset address"} and all(k["decision"] == "open" for k in K)
# %%
print([number(x) for x in ("0x00000080", "32'h0000_0080", "128")]); assert len({number(x) for x in ("0x00000080", "32'h0000_0080", "128")}) == 1
