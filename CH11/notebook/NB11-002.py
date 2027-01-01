# %% [markdown]
# # NB11-002 First-Divergence Trace Comparator
# **Predict:** with defects in rows 4 and 7, only row 4 is reported.
# %%
import sys; sys.path.insert(0, "../model")
from step_model import *; from trace_compare import *; import programs as pg
s, rows = pg.execute(pg.C, {}, {}, 0, 24); ref = [dict(zip(SCHEMA, map(str, row_text("C", i, q)))) for i, q in enumerate(rows)]
print("clean trace:", report(compare(ref, [dict(q) for q in ref])))
# %%
bad = [dict(q) for q in ref]; bad[4]["next_pc"] = "0000000c"; d = compare(ref, bad); print("one defect:", report(d)); assert (d["row"], d["field"], d["expected"], d["actual"]) == (4, "next_pc", "00000004", "0000000c")
bad[7]["rd_data"] = "00000014"; d2 = compare(ref, bad); print("\ntwo defects: row", d2["row"], "field", d2["field"], "(the later defect in row 7 is not reported)"); assert d2 == d
bad[4]["next_pc"] = ref[4]["next_pc"]; d3 = compare(ref, bad); print("first defect repaired: row", d3["row"], "field", d3["field"]); assert (d3["row"], d3["field"]) == (7, "rd_data")
bad[7]["rd_data"] = ref[7]["rd_data"]; print("both repaired:", report(compare(ref, bad))); assert compare(ref, bad) is None
print("short trace:", compare(ref, ref[:-1])["field"]); assert compare(ref, ref[:-1])["field"] == "row count"
