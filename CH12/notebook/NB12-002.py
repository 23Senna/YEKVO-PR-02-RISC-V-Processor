# %% [markdown]
# # NB12-002 Authority-Layer Classifier
# **Predict:** all files have the extension .txt, so only the content can separate them. Counted by hand: 1 normative, 9 project, 4 executable, 2 implementation, 4 evidence.
# %%
import sys; sys.path.insert(0, "../model")
from layers import *; from collections import Counter
R = {p.name: classify(p.read_text(encoding="utf-8")) for p in sorted(Path("../lab_pack").glob("*.txt"))}
for f, r in R.items(): print(f, r["layer"], r["name"], "|", r["family"], "|", r["confidence"], "|", r["reason"][:60])
n = Counter(r["name"] for r in R.values()); print(dict(n)); assert n == dict(Normative=1, Project=9, Executable=4, Implementation=2, Evidence=4)
# %%
print("empty file:", classify("")); assert classify("")["layer"] == 0
