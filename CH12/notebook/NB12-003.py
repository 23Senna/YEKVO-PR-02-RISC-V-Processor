# %% [markdown]
# # NB12-003 Traceability Graph Builder
# **Predict:** at least one complete path from the need to evidence, and two open links.
# %%
import sys; sys.path.insert(0, "../model")
from trace_graph import *; E = load("../docs/trace_edges.csv"); print("links without proof:", verify(E)); assert not verify(E)
for p in paths(E): print(len(p), " -> ".join(x.split(":")[0] for x in p))
print("open:", [e["to"] for e in E if e["kind"] == "missing"]); assert paths(E) and sum(e["kind"] == "missing" for e in E) == 2
# %%
# only explicit links: is there still a path? The need is not written down, so the answer must be no.
print("explicit only:", len(paths([e for e in E if e["kind"] == "explicit"]))); assert not paths([e for e in E if e["kind"] == "explicit"])
