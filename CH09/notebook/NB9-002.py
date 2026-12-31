# %% [markdown]
# # NB9-002 Independent Control Oracle
# Oracle: CH09/model/control_oracle.py, one table row per class. Unit tests: test_control_oracle.py.
# **Predict:** one status for every input; a wrong expected record must fail.
# %%
import sys, subprocess; sys.path.insert(0, "../model")
from control_oracle import *
n = dict(supported=0, deferred=0, illegal=0)
for o in range(128):
    for f3 in range(8):
        for f7 in range(128):
            c = decode(f7 << 25 | f3 << 12 | o); s = [k for k in n if c[k]]; assert len(s) == 1 and (s == ["supported"] or not (c["rf_we"] or c["branch"] or c["jal"] or c["jalr"])); n[s[0]] += 1
print("131072 opcode, funct3, funct7 combinations:", n)
want = dict(LOAD="illegal"); got = [k for k in n if decode(0x00C2A503)[k]][0]; print("expected record 'LOAD is illegal':", "PASS" if got == want["LOAD"] else "FAIL (oracle says " + got + ")"); want["LOAD"] = "deferred"; print("repaired record 'LOAD is deferred':", "PASS" if got == want["LOAD"] else "FAIL"); assert got == "deferred"
print(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", "../model"], capture_output=True, text=True).stdout.splitlines()[-1])
