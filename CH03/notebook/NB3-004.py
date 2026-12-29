# %% [markdown]
# # NB3-004 FSM Trace
# **Predict:** a start during WORK is ignored; an illegal state goes to IDLE whatever the inputs are.
# %%
import sys; sys.path.insert(0, "../model")
from seq import fsm3
def trace(name, ev, s="IDLE"):
    t = [s]
    for e in ev: s = fsm3(s, *e); t.append(s)
    print(f"{name:18}", " -> ".join(t)); return t
assert trace("legal", [(1,0,0),(0,1,0),(0,0,1)]) == ["IDLE","WORK","DONE","IDLE"]
assert trace("delayed complete", [(1,0,0),(0,0,0),(0,0,0),(0,1,0),(0,0,1)])[-1] == "IDLE"
assert trace("repeated start", [(1,0,0),(1,0,0),(1,1,0),(1,0,0),(0,0,1)]) == ["IDLE","WORK","WORK","DONE","DONE","IDLE"]
assert trace("illegal recovery", [(1,1,1),(1,0,0)], "ILLEGAL") == ["ILLEGAL","IDLE","WORK"]
# %% [markdown]
# **Reflect.** The model uses names, not encodings, so an encoding mistake in RTL cannot be copied into it.
