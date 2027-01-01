# %% [markdown]
# # NB14-004 Pipeline Mutation Signature Search
# Ten defects. The predictions in `CH14/expected/mutations.csv` were committed before the first run. The observations come from the RTL with each defect (`CH14/toolchain/checkers.py`).
# %%
import csv
M = list(csv.DictReader(open("../../evidence/CH14/checker_matrix.csv"))); P = list(csv.DictReader(open("../expected/mutations.csv"))); assert len(M) == len(P) == 10
for p, m in zip(P, M): print(f"{m['no']:>2} {m['defect']:42} {m['prediction']:9} {m['first_difference']}"); print(f"   schedule: {m['schedule']} | bundle: {m['bundle']} | invariant: {m['invariant']} | commits: {m['architecture']}")
print(sum(m["prediction"] == "equal" for m in M), "of 10 predictions equal"); assert all(m["prediction"] == "equal" for m in M)
# %%
for c in ("schedule", "bundle", "invariant", "architecture"): print(f"{c:13} sees {sum(m[c] != 'none' for m in M)} of 10 defects; missed: {[int(m['no']) for m in M if m[c] == 'none']}")
# %% [markdown]
# No single checker sees all ten defects. Defect 5 never appears in the commits. Defects 3, 6 and 7 do not disturb the schedule or the bundles.
