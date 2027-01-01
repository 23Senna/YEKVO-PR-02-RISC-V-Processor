# %% [markdown]
# # NB11-004 Random Short-Program Generator
# 10 to 50 instructions, legal registers, aligned data inside 1 KB, forward jumps and counted loops. The same seed must give the same program.
# %%
import sys; sys.path.insert(0, "../model")
from collections import Counter
from step_model import *; from programs import *
H = Counter(); lens = []; steps = []; stops = 0
for seed in [*FIVE_SEEDS, *range(SEED, SEED + 400)]:
    src, g = random_program(seed); assert (src, g) == random_program(seed); im = assemble(src); s, rows = run(im, 1000, State(0, g)); ok = rows[-1]["status"] == "deferred" and all(q["status"] == "supported" for q in rows[:-1]); stops += not ok
    assert all(0 <= q["ea"] < 1024 for q in rows if q["ea"] is not None); lens.append(len(im)); steps.append(len(rows)); H.update(CLASS[decode(w)["name"]] for w in list(im.values())[:-1])
    if seed in FIVE_SEEDS: print(f"seed {seed}: {len(im)} instructions, {len(rows)} trace rows, ends at the final ECALL: {ok}")
print(f"{len(lens)} programs, length {min(lens)} to {max(lens)}, trace rows {min(steps)} to {max(steps)}, unexpected stops: {stops}"); assert stops == 0 and min(lens) >= 10 and max(lens) <= 50
print("instructions per class:", dict(sorted(H.items())))
print("\nseed 1, first ten lines:"); print("\n".join(random_program(1)[0][:10]))
