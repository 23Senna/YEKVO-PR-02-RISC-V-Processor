"""Chapter 3 reference models. Symbolic states and tables; RTL encodings appear only when vectors are written."""
SEED = 20261229
def sample(transitions, edges, initial=0):
    """Idealized edge sampling: transitions = [(time, value)], edges = [time]. Returns the captured sequence."""
    out = []
    for e in edges:
        v = initial
        for t, x in transitions:
            if t < e: v = x                       # strictly before the edge
        out.append(v)
    return out
def register(q, d, enable, reset=0): return 0 if reset else (d if enable else q)
def count(c, width, enable, reset=0, step=1): return 0 if reset else ((c + step) % 2 ** width if enable else c)
FSM3 = {("IDLE", "start"): "WORK", ("WORK", "complete"): "DONE", ("DONE", "ack"): "IDLE"}
def fsm3(state, start, complete, ack):
    if state not in ("IDLE", "WORK", "DONE"): return "IDLE"
    active = {n for n, v in (("start", start), ("complete", complete), ("ack", ack)) if v}
    return next((FSM3[k] for k in FSM3 if k[0] == state and k[1] in active), state)
SEQ = {"IDLE": ("start", "LOAD"), "LOAD": ("load", "EXECUTE"), "EXECUTE": ("execute", "DONE"), "DONE": (None, "IDLE")}
def sequencer(state, **ev):
    if state not in SEQ: return "IDLE"
    need, nxt = SEQ[state]
    return nxt if need is None or ev.get(need) else state
def next_pc(pc, reset=0, branch=None): return 0 if reset else (branch if branch is not None else (pc + 4) % 2 ** 32)
