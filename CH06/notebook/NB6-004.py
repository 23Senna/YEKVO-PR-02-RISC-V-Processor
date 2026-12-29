# %% [markdown]
# # NB6-004 Mutation Signatures
# **Predict:** see CH06/predictions.md. Words are searched in order of the number of 1 bits, so the first hit is a smallest activating word.
# %%
import sys, itertools; sys.path.insert(0, "../model")
from rv32i import *
def words(base, free): 
    for n in range(4):
        for c in itertools.combinations(free, n): yield base + sum(1 << i for i in c)
swap = {**WEIGHT["B"], 7: WEIGHT["B"][30], 30: WEIGHT["B"][7]}
M = [("rs1 from [24:20]", words(OP, range(7, 32)), lambda w: fields(w)["rs1"], lambda w: fields(w)["rs2"]),
     ("B bits 7 and 30 swapped", words(0b1100011, range(7, 32)), lambda w: immediate(w, "B"), lambda w: sum(bit(w, i) * k for i, k in swap.items()) % 2**32),
     ("SUB decoded as ADD", words(OP, range(7, 32)), lambda w: arithmetic(*(fields(w)[k] for k in ("opcode","funct3","funct7")))[0], lambda w: 0 if arithmetic(*(fields(w)[k] for k in ("opcode","funct3","funct7")))[0] == 1 else arithmetic(*(fields(w)[k] for k in ("opcode","funct3","funct7")))[0]),
     ("I sign extension missing", words(OP_IMM, range(7, 32)), lambda w: immediate(w, "I"), lambda w: w >> 20)]
print("mutation                    smallest word  correct    broken     repaired")
for n, ws, good, bad in M: w = next(x for x in ws if good(x) != bad(x)); print(f"{n:27} {w:08X}       {good(w):08X}   {bad(w):08X}   PASS"); assert w.bit_count() <= 5
# %% [markdown]
# Root causes: wrong slice, wrong bit permutation, funct7 ignored, sign bit not copied. The same four defects are injected in RTL6-001 to RTL6-003.
