# %% [markdown]
# # NB3-003 Counter Boundary Campaign
# **Predict:** for every width 2 to 8 the counter returns to 0 after 2^N steps, holds when disabled, and resets to 0.
# %%
import sys; sys.path.insert(0, "../model")
from seq import count
print("width period  max->next  hold at max  hold at 0  reset at max-1")
for w in range(2, 9):
    c, seq = 0, []
    for _ in range(2 ** w): seq.append(c); c = count(c, w, 1)
    m = 2 ** w - 1; row = (len(set(seq)), count(m, w, 1), count(m, w, 0), count(0, w, 0), count(m - 1, w, 1, reset=1))
    print(f"{w:>5} {row[0]:>6}  {m}->{row[1]:<6} {row[2]:>8} {row[3]:>10} {row[4]:>10}"); assert seq == list(range(2 ** w)) and c == 0 and row[1:] == (0, m, 0, 0)
# %% [markdown]
# **Reflect.** The wrap is modulo behaviour, not an error, unless the specification asks for saturation.
