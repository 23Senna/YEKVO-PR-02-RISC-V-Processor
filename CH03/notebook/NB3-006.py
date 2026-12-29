# %% [markdown]
# # NB3-006 Synchronizer Intuition
# **Actual MTBF depends on characterized technology and approved analysis assumptions.** All constants here are normalized to 1.
#
# **Predict:** doubling the destination clock or the event rate doubles the failure rate at the same resolution time. One extra time constant lowers it by e (2.72).
# %%
from math import exp
rate = lambda fclk=1, fdata=1, t=0: fclk * fdata * exp(-t)      # relative failure rate, t in time constants
for n, v in (("baseline", rate()), ("clock x2", rate(fclk=2)), ("event rate x2", rate(fdata=2)), ("+1 time constant", rate(t=1)), ("+5", rate(t=5)), ("+10", rate(t=10))): print(f"{n:18} relative failure rate {v:.6f}  relative MTBF {1/v:.1f}")
assert rate(fclk=2) == 2 and rate(fdata=2) == 2 and abs(1 / rate(t=1) - 2.71828) < 1e-4
# %% [markdown]
# **Reflect.** In a real design a faster clock also shortens the resolution time, so the effect is worse than x2. The second flip-flop helps because time appears in the exponent.
