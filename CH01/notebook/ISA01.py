# %% [markdown]
# # ISA01-001 to ISA01-003 and the Bitfield Inspector (notebook part)
# %%
import sys; sys.path.insert(0, "../model")
from bits import inspect, to_bits, as_signed, field, rebuild
for h, f in (("003100B3", (0x33, 1, 2, 3, 0)), ("FFF28293", (0x13, 5, 5, 31, 0x7F)), ("00000013", (0x13, 0, 0, 0, 0))):
    r = inspect(h); w = int(h, 16); print(r["hex"], r["binary"], "unsigned", r["unsigned"], "signed", r["signed"]); print("  ", r["fields"], "rebuilt", r["rebuilt"])
    assert (field(w,6,0), field(w,11,7), field(w,19,15), field(w,24,20), field(w,31,25)) == f and int(r["rebuilt"], 16) == w   # hand values from answers.md
# %% [markdown]
# The five requested slices do not include bits [14:12], so they cannot rebuild the word alone. Adding [14:12] completes it.
# %%
w = 0xFFF28293
try: rebuild([(field(w,h,l),h,l) for h,l in ((31,25),(24,20),(19,15),(11,7),(6,0))])
except ValueError as e: print("without [14:12]:", e)
# %% [markdown]
# ## ISA01-003 sign extension
# %%
p = 0b111111111101; print("unsigned", p, "| signed 12-bit", as_signed(p,12), "| sign-extended", f"0x{as_signed(p,12) & 0xFFFFFFFF:08X}", "| still", as_signed(as_signed(p,12) & 0xFFFFFFFF, 32))
assert (p, as_signed(p,12), as_signed(p,12) & 0xFFFFFFFF) == (4093, -3, 0xFFFFFFFD)
