# %% [markdown]
# # NB14-004 Pipeline Mutation Signature Search
# Ten defects. The predictions in `CH14/expected/mutations.csv` were committed before the first run. The observations come from the RTL with each defect (`CH14/toolchain/checkers.py`).
# %%
import csv
M = list(csv.DictReader(open("../../evidence/CH14/checker_matrix.csv"))); P = list(csv.DictReader(open("../expected/mutations.csv"))); assert len(M) == len(P) == 10
for p, m in zip(P, M): print(f"{m['no']:>2} {m['defect']:42} {m['prediction']:9} {m['first_difference']}"); print(f"   schedule: {m['schedule']} | bundle: {m['bundle']} | invariant: {m['invariant']} | commits: {m['architecture']}")
print(sum(m["prediction"] != "DIFFERENT" for m in M), "of 10 first differences equal;", sum(m["prediction"] == "equal" for m in M), "of 10 equal in every checker"); assert all(m["prediction"] != "DIFFERENT" for m in M)
# %% [markdown]
# Two predictions were incomplete.
# - Defect 5: the prediction said that the architecture checker sees nothing. The commit records are indeed correct, but this checker also compares all registers, and x31 was changed by an empty slot.
# - Defect 8: the prediction missed the schedule checker. The wrong target is written to the PC, so the next fetch address is also wrong.
# %%
for c in ("schedule", "bundle", "invariant", "architecture"): print(f"{c:13} sees {sum(m[c] != 'none' for m in M)} of 10 defects; missed: {[int(m['no']) for m in M if m[c] == 'none']}")
# %% [markdown]
# The architecture checker sees all ten defects, but defects 2, 4, 5 and 11 later than another checker. Only the other checkers show the stage in which the error starts. Defects 3, 6 and 7 are seen only by the architecture checker.
