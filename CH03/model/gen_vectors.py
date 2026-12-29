import random
from pathlib import Path
from seq import *
out = Path(__file__).resolve().parents[2] / "evidence/CH03/vectors"; out.mkdir(parents=True, exist_ok=True); r = random.Random(SEED)
def spaced(st):
    """Inject a fault only when the previous cycle had no reset and no fault, so reset and recovery stay separately checkable."""
    out = [st[0]]
    for x in st[1:]: out.append((x[0], 0 if out[-1][0] or out[-1][1] else x[1], *x[2:]))
    return out
# counter: full period of every width, disabled around the boundary, reset near the boundary
st = [(1, 0), (1, 1)] + [(0, 1)] * 255 + [(0, 0)] * 2 + [(0, 1)] + [(0, 0)] * 2 + [(0, 1)] * 14 + [(1, 1)] + [(0, 1)] * 3 + [(int(r.random() < .05), r.getrandbits(1)) for _ in range(200)]
c = {w: 0 for w in range(2, 9)}; L = []
for rs, en in st:
    c = {w: count(c[w], w, en, rs) for w in c}; L.append(" ".join(map(str, (rs, en, *c.values()))))
(out / "counter.txt").write_text("\n".join(L) + "\n")
# up/down: zero decrement, maximum increment, adjacent direction change, disabled during change, reset with enable
st = [(1, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1), (0, 1, 1), (0, 1, 1), (0, 0, 0), (0, 1, 0), (1, 1, 1), (1, 1, 0)] + [(0, 1, 1)] * 17 + [(0, 1, 0)] * 17 + [(int(r.random() < .05), r.getrandbits(1), r.getrandbits(1)) for _ in range(300)]
v = 0; L = []
for rs, en, up in st: v = count(v, 4, en, rs, 1 if up else -1); L.append(f"{rs} {en} {up} {v}")
(out / "updown.txt").write_text("\n".join(L) + "\n")
ENC = {"IDLE": 0, "WORK": 1, "DONE": 2}
st = [(1,0,1,0,0), (0,0,0,0,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1), (0,0,0,0,0), (0,0,0,1,0), (0,0,1,1,0), (0,0,0,0,0), (0,0,0,0,1), (0,1,1,1,1), (0,0,1,0,0), (0,1,0,0,0), (0,0,1,0,0), (1,0,0,1,0), (0,0,1,0,0), (0,0,0,1,0), (1,0,0,0,0)]
st += [(int(r.random() < .05), int(r.random() < .05), *(r.getrandbits(1) for _ in range(3))) for _ in range(300)]
s = "IDLE"; L = []; seen = set()
for rs, f, a, b, k in spaced(st):
    p = "ILLEGAL" if f else s; s = "IDLE" if rs else fsm3(p, a, b, k); seen.add((p, s)); L.append(f"{rs} {f} {a} {b} {k} {ENC[s]} {int(s == 'WORK')} {int(s == 'DONE')}")
(out / "fsm3.txt").write_text("\n".join(L) + "\n")
ENC = {"IDLE": 0, "LOAD": 1, "EXECUTE": 2, "DONE": 3}
st = [(1,0,1,0,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1), (0,0,0,0,0), (0,0,0,1,0), (0,0,1,1,0), (0,0,0,0,1), (0,0,1,0,0), (0,0,0,0,0),      # reset, start, delays, DONE, early start
      (0,0,1,0,0), (1,0,0,1,0), (0,0,1,0,0), (0,0,0,1,0), (1,0,0,0,1), (0,0,1,0,0), (0,0,0,1,0), (0,0,0,0,1), (1,0,1,0,0)]                          # reset from LOAD, EXECUTE, DONE
st += [x for k in range(4, 8) for x in ((0,0,0,0,0), (0,k,1,1,1), (0,0,1,0,0), (0,0,0,0,0), (1,0,0,0,0))]                                                        # each illegal encoding
st += [(int(r.random() < .05), r.choice([4,5,6,7]) if r.random() < .05 else 0, *(r.getrandbits(1) for _ in range(3))) for _ in range(300)]
s = "IDLE"; L = []; arcs = set()
for rs, f, a, b, k in spaced(st):
    p = "ILLEGAL" if f else s; s = "IDLE" if rs else sequencer(p, start=a, load=b, execute=k); arcs.add((p, s, "reset" if rs else ""))
    L.append(f"{rs} {f} {a} {b} {k} {ENC[s]} {int(s == 'LOAD')} {int(s == 'EXECUTE')} {int(s == 'DONE')}")
(out / "sequencer.txt").write_text("\n".join(L) + "\n")
assert all(any(l.split()[1] == str(k) for l in L) for k in range(4, 8)), "every illegal encoding must be injected"
need = {("IDLE","LOAD",""), ("LOAD","LOAD",""), ("LOAD","EXECUTE",""), ("EXECUTE","EXECUTE",""), ("EXECUTE","DONE",""), ("DONE","IDLE",""), ("ILLEGAL","IDLE","")} | {(x,"IDLE","reset") for x in ("LOAD","EXECUTE","DONE")}
assert need <= arcs and {("IDLE","WORK"), ("WORK","WORK"), ("WORK","DONE"), ("DONE","DONE"), ("DONE","IDLE"), ("ILLEGAL","IDLE")} <= seen
print(f"seed {SEED}: all required transitions of both state machines are present in the vectors")
