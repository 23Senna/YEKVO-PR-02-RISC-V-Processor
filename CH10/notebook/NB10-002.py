# %% [markdown]
# # NB10-002 Load/Store Oracle
# Oracle: CH10/model/memory_model.py, one entry per byte. Unit tests: test_memory_model.py.
# **Predict:** a big-endian expected value must fail.
# %%
import sys, csv, subprocess; sys.path.insert(0, "../model")
from memory_model import *
# all directed cases: word 807F80FF, rs2 A1B2C3D4, every offset
W0, V = 0x807F80FF, 0xA1B2C3D4; rows = []
for n, k in [(v[0], v[1]) for v in LOADS.values()] + [(v[0], v[1]) for v in STORES.values()]:
    for o in range(4):
        m = MemCore([W0]); m.f.write(1, 5, 0); m.f.write(1, 6, V); q = m.step(lx(n, 10, o, 5) if n[0] == "L" else sx(n, 6, o, 5)); ok = q["status"][0]; assert bool(ok) == (o % k == 0)
        rows.append((n, o, "accepted" if ok else "misaligned", q["read"], q["write"], f"{q['load']:08X}" if q["read"] else "-", f"{q['wdata']:08X}" if q["write"] else "-", f"{q['wstrb']:04b}" if q["write"] else "-", f"{m.m.word(0):08X}"))
print("instr offset status      read write rd        wdata     strobes memory after"); [print(f"{q[0]:6}{q[1]:<6} {q[2]:11} {q[3]:<4} {q[4]:<5} {q[5]:9} {q[6]:9} {q[7]:7} {q[8]}") for q in rows]
with open("../../evidence/CH10/nb10_002_access_matrix.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["instruction", "offset", "status", "read", "write", "rd_value", "write_data", "strobes", "memory_word_after"]); c.writerows(rows)
print(sum(q[2] == "accepted" for q in rows), "accepted,", sum(q[2] != "accepted" for q in rows), "misaligned")
# %%
# wrong endian mapping: byte 0 is taken from bits [31:24]
W1 = 0x11223344; want = [0x44, 0x33, 0x22, 0x11]; big = [W1 // 256 ** (3 - i) % 256 for i in range(4)]; good = ByteMemory([W1]).read(0, 4)
print("bytes of 11223344 at offsets 0 to 3, expected", [f"{x:02X}" for x in want]); print("  big-endian mapping  ", [f"{x:02X}" for x in big], "PASS" if big == want else "FAIL"); print("  repaired mapping    ", [f"{x:02X}" for x in good], "PASS" if good == want else "FAIL"); assert big != want == good
m = ByteMemory(); r = random.Random(SEED); n = 0
for _ in range(20000): a, k, v = r.randrange(1024), r.choice((1, 2, 4)), r.getrandbits(32); a -= a % k; m.write(a, v, k); assert extend(m.read(a, k), False) == v % 256 ** k; n += 1
print(n, "random store-then-load pairs return the stored bytes")
print(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", "../model"], capture_output=True, text=True).stdout.splitlines()[-1])
