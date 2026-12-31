# %% [markdown]
# # ISA10-001 to ISA10-005 (model side; assembler and Spike side in toolchain/crosscheck.py)
# %%
import sys; sys.path.insert(0, "../model")
from memory_model import *
def one(w, words, x5=0, x6=0): m = MemCore(words); m.f.write(1, 5, x5); m.f.write(1, 6, x6); return m.step(w), m
print("ISA10-001 byte 80:", *[f"{t} {one(lx(n, 10, 0, 5), [0x80])[0]['wb']:08X}" for t, n in (("lb x10,0(x5)", "LB"), ("lbu x11,0(x5)", "LBU"))]); assert one(lx("LB", 10, 0, 5), [0x80])[0]["wb"] == 0xFFFFFF80 and one(lx("LBU", 10, 0, 5), [0x80])[0]["wb"] == 0x80
print("ISA10-002 halfword 8000 at offset 2:", *[f"{t} {one(lx(n, 10, 2, 5), [0x80000000])[0]['wb']:08X}" for t, n in (("lh x10,2(x5)", "LH"), ("lhu x11,2(x5)", "LHU"))]); assert one(lx("LH", 10, 2, 5), [0x80000000])[0]["wb"] == 0xFFFF8000 and one(lx("LHU", 10, 2, 5), [0x80000000])[0]["wb"] == 0x8000
print("ISA10-003 sb x6,n(x5), x6 = A1B2C3D4, memory 00000000")
for o in range(4): q, m = one(sx("SB", 6, o, 5), [0], 0, 0xA1B2C3D4); print(f"  offset {o}: data {q['wdata']:08X} strobes {q['wstrb']:04b} memory {m.m.word(0):08X}"); assert m.m.word(0) == 0xD4 * 256 ** o
print("ISA10-004 alignment")
for n, k in (("LH", 2), ("LW", 4), ("SW", 4)): s = ["accepted" if one(lx(n, 10, o, 5) if n[0] == "L" else sx(n, 6, o, 5), [1])[0]["status"][0] else "misaligned" for o in range(4)]; print(f"  {n}: ", s); assert [x == "accepted" for x in s] == [o % k == 0 for o in range(4)]
q, m = one(lx("LW", 0, 0, 5), [0xA1B2C3D4]); print(f"ISA10-005 lw x0,0(x5): read request {q['read']}, memory data {q['rdata']:08X}, x0 = {m.f.read(0)}"); assert q["read"] == 1 and m.f.read(0) == 0
