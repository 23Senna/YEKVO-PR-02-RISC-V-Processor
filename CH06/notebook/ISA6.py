# %% [markdown]
# # ISA6-001 to ISA6-005 (model side; assembler side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from rv32i import *
a, s = 0x00C283B3, 0x40C283B3
print(f"{a:032b}", fields(a)); print("changed bits ADD -> SUB:", [i for i in range(32) if bit(a ^ s, i)]); assert a ^ s == 1 << 30 and arithmetic(0x33, 0, 0)[0] == 0 and arithmetic(0x33, 0, 32)[0] == 1
for v in (2047, 2046, -2047, -2048): w = enc_i(v, 0, 0, 5); print(f"addi x5,x0,{v}: {w:08X} bit31={w >> 31} immediate={immediate(w, 'I'):08X}")
print(f"srai x10,x11,4 predicted {enc_i(32*32+4, 11, 5, 10):08X}")
