"""Availability and schedule model of Chapter 15: who produces a source, is the value ready, and does the reader wait?
It knows instruction numbers (age), classes and register numbers. It knows no values and no muxes. Results come from the Chapter 11 step model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH14/model"))
from hazard_profile import *
from pipe_schedule import STAGES, commit_cycles, fetch_list, table
RF, MEM_WB, EX_MEM, WB_ID, STALL = "RF", "MEM/WB", "EX/MEM", "WB to ID", "STALL"
CODE = {RF: 0, WB_ID: 0, MEM_WB: 1, EX_MEM: 2}
USES = {"OP": (1, 1), "STORE": (1, 1), "BRANCH": (1, 1), "OP-IMM": (1, 0), "LOAD": (1, 0), "JALR": (1, 0)}
def reads(row):
    """Registers of operand rs1 and rs2, None when the instruction does not read the field or reads x0."""
    d = row["decoded"]; u = USES.get(CLASS.get(d["name"]), (0, 0)) if d["status"] != "illegal" else (0, 0); return tuple((d[f] or None) if k else None for f, k in zip(("rs1", "rs2"), u))
def is_load(row): return CLASS.get(row["decoded"]["name"]) == "LOAD"
def choose(rs, older, rows):
    """older: [(age, stage)] of the older instructions that are still in the pipeline. The youngest legal writer of rs owns the value."""
    w = [(age, st) for age, st in older if age is not None and rows[age]["rd_we"] and rows[age]["rd"] == rs]
    if rs is None or not w: return RF, None
    age, st = max(w)
    if st == "EX": return (STALL if is_load(rows[age]) else EX_MEM), age      # one cycle later this producer is in EX/MEM
    return (MEM_WB if st == "MEM" else WB_ID), age
def simulate(rows, slots, chooser=choose):
    """One dict per cycle: stages, stall, sources of the instruction in EX, sources found in ID, and store-to-load. Ends with one empty cycle."""
    F = fetch_list(slots); S = [F[0], None, None, None, None]; n = 1; ex = ((RF, None), (RF, None)); out = []
    while True:
        IF, ID, EX, ME, WB = S; idc = tuple(chooser(r, [(EX, "EX"), (ME, "MEM"), (WB, "WB")], rows) for r in (reads(rows[ID]) if ID is not None else (None, None))); stall = any(c[0] == STALL for c in idc)
        hit = ME is not None and WB is not None and rows[ME]["mem_read"] and rows[WB]["mem_write"] and rows[ME]["mem_addr"] == rows[WB]["mem_addr"]
        wb = tuple(WB is not None and ID is not None and r is not None and bool(rows[WB]["rd_we"]) and rows[WB]["rd"] == r for r in (reads(rows[ID]) if ID is not None else (None, None)))
        out.append(dict(stages=S, stall=stall, wb=wb, ex=ex if EX is not None else ((RF, None), (RF, None)), id=idc, store=bool(hit)))
        if all(x is None for x in S) and n >= len(F): return out
        if stall: S = [IF, ID, None, EX, ME]; ex = ((RF, None), (RF, None))
        else: S = [F[n] if n < len(F) else None, IF, ID, EX, ME]; n += 1; ex = idc
def line(c):
    """Cycle of the test vector: five stages, stall, source codes in EX, write-back to ID, store to load."""
    b = [int(x) for x in c["wb"]] if not c["stall"] else [0, 0]   # WB offers its value to ID; a younger producer overrides it later in EX
    return " ".join("-1" if x is None else str(x) for x in c["stages"]) + f" {int(c['stall'])} {CODE[c['ex'][0][0]]} {CODE[c['ex'][1][0]]} {b[0]} {b[1]} {int(c['store'])}"
def flow_slots(rows, gap=lambda: 0):
    """Profile of Chapter 15: no empty slots for data. Only after a taken branch, jump or unhandled instruction the next one comes 5 slots later."""
    s = []
    for i, q in enumerate(rows): s.append((0 if not s else s[-1] + (FLOW if moves(rows[i - 1]) else 1)) + gap())
    return s
def dependencies(rows):
    """Program-order dependency table: reader, operand, register, youngest older writer, distance. Looks at the whole program, not at the pipeline."""
    t = []; last = {}
    for i, q in enumerate(rows):
        for o, r in zip(("rs1", "rs2"), reads(q)):
            if r is not None and r in last: t.append((i, o, r, last[r], i - last[r]))
        if q["rd_we"]: last[q["rd"]] = i
    return t
