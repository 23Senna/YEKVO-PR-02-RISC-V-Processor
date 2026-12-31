# %% [markdown]
# # NB8-002 Independent Datapath Oracle
# Oracle: CH08/model/datapath_oracle.py. Arithmetic comes from the Chapter 4 oracle and register rules from the Chapter 5 oracle.
# **Predict:** no broken rule in 10,000 seeded transactions; a wrong expectation must fail.
# %%
import sys, random, subprocess; sys.path.insert(0, "../model")
from datapath_oracle import *
r = random.Random(SEED); f = RegFile(); [f.write(1, i, r.getrandbits(32)) for i in range(1, 32)]; bad = ill = wr = 0
for _ in range(10000):
    a1, a2, rd, imm, pc = r.randrange(32), r.randrange(32), r.randrange(32), r.getrandbits(32), r.getrandbits(30) * 4; a, b, w, we, op = r.randrange(4), r.randrange(2), r.randrange(4), r.randrange(2), r.randrange(10); old = dict(f.x)
    q = transact(f, pc, a1, a2, rd, imm, op, a, b, w, we); src = [old.get(a1, 0), pc, 0, 0][a]; value = [q["alu"], (pc + 4) % M, imm, 0][w]
    legal = a < 2 and w < 3; new = dict(old); new.update({rd: value} if legal and we and rd else {}); bad += (q["a"], q["b"], q["wb"], q["illegal"]) != (src, imm if b else old.get(a2, 0), value, not legal) or f.x != new or f.read(0) != 0; ill += not legal; wr += q["commit"]
print(f"seed {SEED}: 10000 transactions, {ill} illegal, {wr} register writes, {bad} mismatches"); assert bad == 0
# %%
def expect(value): g = RegFile(); g.write(1, 5, 7); return "PASS" if transact(g, 0x200, 5, 5, 1, 0, 0, 0, 0, 1, 1)["after"] == value else "FAIL"
print("link at PC 0x200, wrong expectation 0x200:", expect(0x200)); print("link at PC 0x200, repaired expectation 0x204:", expect(0x204)); assert (expect(0x200), expect(0x204)) == ("FAIL", "PASS")
print(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", "../model"], capture_output=True, text=True).stdout.splitlines()[-1])
