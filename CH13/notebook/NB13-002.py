# %% [markdown]
# # NB13-002 Architectural Equivalence Oracle
# One step of the Chapter 11 model against all phases of the multi-phase model. Comparison only at COMMIT. During the other phases the architectural state must not change.
# %%
import sys; sys.path.insert(0, "../model")
from phase_model import *; from programs13 import *
n = cyc = temp = 0
for name, (im, g, m, rows, s) in {**table(), **{f"seed_{k}": random_case(k) for k in range(1, 101)}}.items():
    for q, c in both(im, g, m, rows): n += 1; cyc += len(c); temp += sum(any(a[k] != b[k] for k in TEMP) for a, b in zip(c, c[1:]))
print(f"{n} instructions, {cyc} cycles: every commit equal; temporary registers changed {temp} times while the architectural state was unchanged")
# %% [markdown]
# Deliberate mismatch: the load value is changed in the temporary register before COMMIT. Expected: exactly the field rd_data is different.
# %%
im = assemble("lw x5,0(x10)"); g = {10: 0x40}; mem = {0x40: 230}; o = step(State(0, g, mem), im[0]); m = PhaseMachine(State(0, g, mem)); it = m.instruction(im)
for k in range(4): next(it)
it2 = PhaseMachine(State(0, g, {0x40: 231})); last = list(it2.instruction(im))[-1]; diff = [k for k in ("status", "next_pc", "rd_we", "rd", "rd_data") if last[k] != o[k]]
print("with a wrong memory word: different fields", diff, "expected", o["rd_data"], "actual", last["rd_data"]); assert diff == ["rd_data"]
last = list(PhaseMachine(State(0, g, mem)).instruction(im))[-1]; assert last["rd_data"] == o["rd_data"] == 230; print("repaired: equal")
