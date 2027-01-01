# %% [markdown]
# # NB12-001 Build a Document Inventory
# **Predict:** 13 of the 20 documents state no revision. (The run shows 12: the hand count was wrong, the hand table was right.) None of these may be called current.
# %%
import sys; sys.path.insert(0, "../model")
from intake import *; root = Path("../lab_pack"); R = inventory(root.glob("*.txt"), root, "LP")
for r in R: print(r["id"], r["file"], r["bytes"], r["sha256"][:8], r["revision"], "|", r["status"][:10], "|", r["freshness"])
unknown = [r for r in R if r["revision"] == "unknown"]; print("no revision:", len(unknown)); assert len(unknown) == 12 and not any(r["freshness"] == "current" for r in unknown)
# %%
# the same files in another order give the same inventory
assert inventory(sorted(root.glob("*.txt"), reverse=True), root, "LP") == R; print("repeatable: yes")
