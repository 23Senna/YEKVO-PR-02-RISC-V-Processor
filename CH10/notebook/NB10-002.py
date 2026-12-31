# %% [markdown]
# # NB10-002 Independent Memory Oracle
# Oracle: CH10/model/memory_model.py, one entry per byte. Unit tests: test_memory_model.py.
# **Predict:** a big-endian expected value must fail.
# %%
import sys, subprocess; sys.path.insert(0, "../model")
from memory_model import *
m = ByteMemory(); m.write(0x100, 0x11223344, 4); b = m.read(0x100, 4); print("bytes at 0x100..0x103 after SW 11223344:", [f"{x:02X}" for x in b])
wrong, right = 0x11, 0x44; print(f"expected byte at 0x100 = {wrong:02X} (big-endian):", "PASS" if b[0] == wrong else f"FAIL (oracle says {b[0]:02X})"); print(f"repaired expected byte = {right:02X} (little-endian):", "PASS" if b[0] == right else "FAIL"); assert b[0] == right != wrong
r = random.Random(SEED); n = 0
for _ in range(20000): a, k, v = r.randrange(1024), r.choice((1, 2, 4)), r.getrandbits(32); a -= a % k; m.write(a, v, k); assert extend(m.read(a, k), False) == v % 256 ** k; n += 1
print(n, "random store-then-load pairs return the stored bytes")
print(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", "../model"], capture_output=True, text=True).stdout.splitlines()[-1])
