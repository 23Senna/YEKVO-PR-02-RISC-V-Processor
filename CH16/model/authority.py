"""Schedule and authority model of Chapter 16. It knows program order, instruction classes and register numbers, no values and no valid bits.
Tokens: k >= 0 is instruction k of the accepted path (row k of the Chapter 11 step model). A wrong-path instruction at address pc is -(pc >> 2) - 2.
After a taken branch, a jump or an unhandled instruction the front end goes on with pc + 4 until the owner has decided. Everything younger than the owner is rejected."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH15/model"))
from programs15 import *
wrong = lambda pc: -(pc >> 2) - 2
address = lambda t: (-t - 2) << 2
def moves_pc(row): return row["status"] == "supported" and (CLASS[row["name"]] in ("JAL", "JALR") or bool(row["taken"]))
def leaves(row): return row["status"] != "supported" or moves_pc(row)
def rejected_row(image, pc):
    """What the hazard logic can see of a wrong-path instruction."""
    d = decode(image.get(pc, 0)); return dict(decoded=d, rd=d["rd"], rd_we=int(d["status"] == "supported" and CLASS[d["name"]] not in ("STORE", "BRANCH") and d["rd"] > 0))
def simulate16(image, rows, gaps=(0,)):
    """One dict per cycle: stages, stall, sources, redirect and stop owner, removed tokens. gaps: empty slots before each fetch, repeated."""
    at = lambda t: rows[t] if t >= 0 else rejected_row(image, address(t)); g = [0, gaps[0]]; n = 0; lost = None; none = ((RF, None), (RF, None)); out = []
    def draw():
        nonlocal n, lost
        if g[1] > 0: g[1] -= 1; return None
        if lost is None and n >= len(rows): return None
        g[0] += 1; g[1] = gaps[g[0] % len(gaps)]
        if lost is not None: lost += 4; return wrong(lost - 4)
        n += 1; lost = rows[n - 1]["pc"] + 4 if leaves(rows[n - 1]) else None; return n - 1
    def source(r, older):
        for t, st in older:                                     # from young to old: the first writer of r owns the value
            if r is not None and t is not None and at(t)["rd_we"] and at(t)["rd"] == r: return {"EX": STALL if is_load(at(t)) else EX_MEM, "MEM": MEM_WB, "WB": WB_ID}[st], t
        return RF, None
    S = [draw(), None, None, None, None]; ex = none
    while True:
        IF, ID, EX, ME, WB = S; need = reads(at(ID)) if ID is not None else (None, None); idc = tuple(source(r, ((EX, "EX"), (ME, "MEM"), (WB, "WB"))) for r in need); stall = any(c[0] == STALL for c in idc)
        stop = ME is not None and rows[ME]["status"] != "supported"; assert ME is None or ME >= 0; assert EX is None or EX >= 0 or stop
        turn = EX is not None and EX >= 0 and moves_pc(rows[EX]) and not stop; dead = [t for t, k in ((IF, turn or stop), (ID, turn or stop), (EX, stop)) if k and t is not None]; assert all(t < 0 for t in dead)
        wb = tuple(WB is not None and r is not None and bool(rows[WB]["rd_we"]) and rows[WB]["rd"] == r for r in need); hit = ME is not None and WB is not None and rows[ME]["mem_read"] and rows[WB]["mem_write"] and rows[ME]["mem_addr"] == rows[WB]["mem_addr"]
        out.append(dict(stages=S, stall=stall, ex=ex if EX is not None else none, id=idc, wb=wb, store=bool(hit), redirect=turn, stop=stop, dead=dead))
        if all(x is None for x in S) and n >= len(rows) and lost is None: return out
        if turn or stop: lost = None
        if stop: S = [draw(), None, None, None, ME]; ex = none
        elif turn: S = [draw(), None, None, EX, ME]; ex = none
        elif stall: S = [IF, ID, None, EX, ME]; ex = none
        else: S = [draw(), IF, ID, EX, ME]; ex = idc
def line16(c):
    b = [int(x) for x in c["wb"]] if not c["stall"] else [0, 0]
    return " ".join("-1" if x is None else str(x) for x in c["stages"]) + f" {int(c['stall'])} {CODE[c['ex'][0][0]]} {CODE[c['ex'][1][0]]} {b[0]} {b[1]} {int(c['store'])} {int(c['redirect'])} {int(c['stop'])}"
def ledger(image, rows, cycles):
    """Authority ledger: every fetched token once, in fetch order: (number, pc, accepted, removed by, stage in which it was removed)."""
    t = []; live = []
    for c, w in enumerate(cycles):
        S = w["stages"]
        if c == 0 or not (cycles[c - 1]["stall"] and not (cycles[c - 1]["stop"])):
            if S[0] is not None: t.append([len(t) + 1, S[0] if S[0] >= 0 else address(S[0]), S[0] >= 0, None, None]); live.append((S[0], t[-1]))
        if w["dead"]:
            own = S[3] if w["stop"] else S[2]
            for d in w["dead"]: e = next(x for k, x in reversed(live) if k == d and x[3] is None); e[3] = own; e[4] = STAGES[S.index(d)]
    return [(no, rows[p]["pc"] if ok else p, ok, own, st) for no, p, ok, own, st in t]
