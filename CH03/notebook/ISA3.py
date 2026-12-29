# %% [markdown]
# # ISA3-001 to ISA3-003
# %%
import sys; sys.path.insert(0, "../model")
from seq import next_pc, count
pc, rows = 0, []
for ev, kw in (("reset active", dict(reset=1)), ("normal advance", {}), ("normal advance", {}), ("branch selected", dict(branch=0x20))): n = next_pc(pc, **kw); rows.append(n); print(f"0x{pc:08X}  {ev:16} 0x{n:08X}"); pc = n
assert rows == [0, 4, 8, 0x20]
# %% [markdown]
# ## ISA3-002 Register persistence
# %%
x5, comb, log = 7, 7, []
for ev, w in (("no write", None), ("unrelated instruction", None), ("write x5 = 42", 42), ("read x5", None)):
    x5 = w if w is not None else x5; comb = w                      # combinational 'register': follows its input, nothing is kept
    log.append((x5, comb)); print(f"{ev:22} stored x5 = {x5}   combinational = {comb}")
assert log[-1] == (42, None)
# %% [markdown]
# ## ISA3-003 Retirement counter (4 bits for teaching)
# %%
c, t = 14, []
for retired in (1, 0, 1, 1, 0): c = count(c, 4, retired); t.append(c); print("retired" if retired else "stalled", "->", c)
assert t == [15, 15, 0, 1, 1]
