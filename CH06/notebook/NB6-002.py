# %% [markdown]
# # NB6-002 Immediate Reconstruction
# **Predict:** each immediate equals the chosen signed value; B and J immediates always end in 0.
# %%
import sys; sys.path.insert(0, "../model")
from rv32i import *
C = dict(I=((100,-100,0,2047,-2048), lambda v: enc_i(v,1,0,2)), S=((100,-100,0,2047,-2048), lambda v: enc_s(v,3,1,2)), B=((100,-100,0,4094,-4096), lambda v: enc_b(v,3,1,0)),
         U=((0x12345,0x80000,0,0x7FFFF,0xFFFFF), lambda v: enc_u(v,2)), J=((100,-100,0,1048574,-1048576), lambda v: enc_j(v,1)))
print("format      value  word      immediate")
for k, (vs, f) in C.items():
    for v in vs:
        w = f(v); i = immediate(w, k); want = v << 12 if k == "U" else v % 2**32; print(f"{k:6} {v:>10}  {w:08X}  {i:08X}"); assert i == want and (k not in "BJ" or i % 2 == 0) and (k == "U" or i >> 31 == w >> 31)
print("PASS: 25 boundary cases")
