# %% [markdown]
# # NB5-002 Collision Timeline
# **Predict:** the read shows the old value until the edge and the new value after it.
# %%
import sys; sys.path.insert(0, "../model")
from regfile_model import RegFile
f = RegFile(); f.write(1, 5, 7); print("cycle addr we  old  write data  read before edge  read after edge")
for c, (we, d) in enumerate(((1, 9), (0, 33), (1, 12))): b = f.read(5); f.write(we, 5, d); a = f.read(5); print(f"{c:>5}   x5  {we} {b:>4} {d:>11} {b:>17} {a:>16}"); assert a == (d if we else b)
