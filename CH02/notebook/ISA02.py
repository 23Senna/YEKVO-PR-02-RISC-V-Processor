# %% [markdown]
# # ISA02-001 to ISA02-003
# **Prediction:** four different opcode patterns, so four different categories. Routing never changes the instruction word.
# %%
import sys; sys.path.insert(0, "../model")
from comb import bits, mux, route
words = [0x003100B3, 0x00012083, 0x00112223, 0x00000013]
ops = [format(bits(w, 6, 0), "07b") for w in words]; cats = sorted(set(ops))
for w, o in zip(words, ops): print(f"0x{w:08X} [6:0] = {o}  one-hot category {''.join('1' if c == o else '0' for c in cats)}")
assert ops == ["0110011", "0000011", "0100011", "0010011"] and len(cats) == 4
# %% [markdown]
# ## ISA02-002 routed register fields
# %%
for w in words:
    before = w; print(f"0x{w:08X}", {n: route(w, s)[0] for s, n in enumerate(("[19:15]", "[24:20]", "[11:7]"))}, "word unchanged:", w == before)
# %% [markdown]
# ## ISA02-003 zero- or sign-extended
# %%
p = 0xFFD; z = p; s = p | 0xFFFFF000 if p & 0x800 else p
for c, n in ((0, "zero"), (1, "sign")): print(f"select {c} ({n}-extended): 0x{mux([z, s], c)[0]:08X}")
assert mux([z, s], 1)[0] == 0xFFFFFFFD
# %% [markdown]
# The 12 bits are the same for both. Nothing in the pattern says which reading is wanted, so the control logic must choose from the kind of instruction.
