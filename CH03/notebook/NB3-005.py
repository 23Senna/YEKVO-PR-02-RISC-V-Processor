# %% [markdown]
# # NB3-005 Timing Budget
# **Educational timing arithmetic, not target silicon capability.**
#
# **Predict:** 120 ps + 1800 ps + 90 ps + 150 ps = 2160 ps, about 463 MHz.
# %%
def budget(tcq, tcomb, tsu, tunc): p = tcq + tcomb + tsu + tunc; return p, 1e6 / p
p, f = budget(120, 1800, 90, 150); print(f"minimum period {p} ps, frequency {f:.1f} MHz"); assert p == 2160 and round(f) == 463
# %%
for c in (900, 1800, 3600): q = budget(120, c, 90, 150); print(f"combinational {c} ps -> {q[0]} ps, {q[1]:.0f} MHz")
# %% [markdown]
# **Reflect.** Halving the logic delay does not double the frequency, because 360 ps is fixed cost. Real sign-off needs a library, constraints, layout data and STA.
