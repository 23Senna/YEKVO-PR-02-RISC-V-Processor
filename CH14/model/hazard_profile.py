"""The hazard-free profile of Chapter 14 as executable rules.
RAW:  a register may be read from 4 fetch slots after its writer (the writer has committed before the reader is in ID).
MEM:  a load may read a word from 2 slots after a store to the same word (the store has committed before the load is in MEM).
FLOW: after a taken branch or jump, or an unhandled instruction, the next instruction comes 5 slots later (no younger instruction is in the pipeline)."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH11/model"))
from isa import *
from step_model import TAKEN, State, run, step
RAW, MEM, FLOW = 4, 2, 5
CHAPTER = dict(RAW=15, MEM=15, FLOW=16)
def sources(d):
    c = CLASS.get(d["name"]); s = (d["rs1"], d["rs2"]) if c in ("OP", "STORE", "BRANCH") else (d["rs1"],) if c in ("OP-IMM", "LOAD", "JALR") else (); return {r for r in s if r}
moves = lambda r: r["status"] != "supported" or r["next_pc"] != u32(r["pc"] + 4)
def rule(old, new):
    """Strongest rule between an older and a younger instruction of the sequential trace: (distance, name) or None."""
    if moves(old): return FLOW, "FLOW"
    if old["rd_we"] and old["rd"] in sources(new["decoded"]): return RAW, "RAW"
    if old["mem_write"] and CLASS.get(new["decoded"]["name"]) == "LOAD" and u32(new.get("ea") or 0) & ~3 == old["mem_addr"]: return MEM, "MEM"
def violations(rows, slots):
    """[(rule, older index, younger index, distance, required distance, chapter that solves it)]"""
    v = []
    for i, new in enumerate(rows):
        for j in range(i - 1, -1, -1):
            k = slots[i] - slots[j]
            if k >= FLOW: break
            q = rule(rows[j], new)
            if q and k < q[0]: v.append((q[1], j, i, k, q[0], CHAPTER[q[1]]))
    return v
def issue(rows, gap=lambda: 0):
    """Earliest fetch slot of every instruction that obeys the rules, plus optional extra idle slots."""
    s = []
    for i, new in enumerate(rows):
        c = s[-1] + 1 if s else 0
        for j in range(i - 1, max(-1, i - 6), -1):
            q = rule(rows[j], new)
            if q: c = max(c, s[j] + q[0])
        s.append(c + gap())
    return s

KINDS = ("OP", "OP-IMM", "SHIFT", "LUI", "AUIPC", "LOAD", "STORE", "BRANCH")
def choose_sources(r, pending, regs):
    """A register is safe when none of the last three instructions writes it."""
    safe = [x for x in regs if x not in pending]; return r.choice(safe), r.choice(safe)
def hazard_free_program(seed, n=None, kinds=KINDS):
    """Straight program without idle slots. Returns (source lines, initial registers). Branches are never taken. x27 and x28 point to data."""
    r = random.Random(seed); n = n or r.randrange(12, 50); sp = [0, 1, M - 1, 1 << 31, (1 << 31) - 1, 0x80, 0xFF80]
    init = {i: r.choice(sp) if r.random() < .25 else r.getrandbits(32) for i in range(1, 32)}; init.update({27: 0x100, 28: 0x300}); s = State(0, init); L = []; pend = []; last = None
    by = lambda *c: [k for k, v in CLASS.items() if v in c]; shifts = ["slli", "srli", "srai"]
    for _ in range(n):
        k = r.choice(kinds); a, b = choose_sources(r, pend, range(32)); rd = 0 if r.random() < .08 else r.choice([x for x in range(1, 32) if x not in (27, 28)]); o = None
        if k == "OP": t = f"{r.choice(by('OP'))} x{rd},x{a},x{b}"
        elif k == "OP-IMM": t = f"{r.choice([q for q in by('OP-IMM') if q not in shifts])} x{rd},x{a},{r.randrange(-2048, 2048)}"
        elif k == "SHIFT": t = f"{r.choice(shifts)} x{rd},x{a},{r.randrange(32)}"
        elif k in ("LUI", "AUIPC"): t = f"{k.lower()} x{rd},0x{r.getrandbits(20):x}"
        elif k == "BRANCH": t = f"{r.choice([q for q in TAKEN if not TAKEN[q](s.x[a], s.x[b])])} x{a},x{b},.+{4 * r.randrange(1, 64)}"
        else:
            m = r.choice(by(k))
            while True:
                i = r.randrange(-256, 252); i -= i % SIZE[m]; base = r.choice((27, 28)); o = (init[base] + i) & ~3
                if k == "STORE" or o != last: break
            t = f"{m} x{b if k == 'STORE' else rd},{i}(x{base})"
        q = step(s, list(assemble(t).values())[0]); assert q["status"] == "supported" and not moves(q); L.append(t); pend = [q["rd"], *pend][:3]; last = o if k == "STORE" else None
    return L, init
