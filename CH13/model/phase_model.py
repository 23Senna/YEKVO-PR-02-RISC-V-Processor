"""Multi-phase model of one instruction: temporary registers change in their phase, architectural state only in COMMIT.
The Chapter 11 step model (one step per instruction, no phases) stays the oracle for the architectural result."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH11/model"))
from isa import *
from step_model import ALU, SCHEMA, STATUS, TAKEN, State, row_text, run, step
from schedule import *
sx = lambda v, k: v - (1 << k) if v >> (k - 1) & 1 else v
OWNER = dict(instr_pc="F", a="D", b="D", imm="D", exec="X", cond="X", mdr="M")   # phase that captures each register
TEMP = ("valid", "instr", "instr_pc", "a", "b", "imm", "exec", "cond", "mdr")

class PhaseMachine:
    """None in a temporary register means: the contract does not define this value."""
    def __init__(self, state, lose=None): self.s = state; self.t = dict.fromkeys(TEMP, 0); self.lose = lose   # lose = (register, wrong value): this register does not hold its value
    def snapshot(self): return self.s.pc, tuple(self.s.x), tuple(sorted(self.s.words().items()))
    def instruction(self, image):
        """Generator: one dict per clock cycle, with the values that are visible during that cycle. The commit facts are in the last one."""
        s, t = self.s, self.t; w = image.get(s.pc, 0); d = decode(w); n = d["name"]; c = CLASS.get(n); early = d["status"] != "supported"; path = expected_phases(c, early); out = None
        for p in path:
            if self.lose and p in path[path.find(OWNER[self.lose[0]]) + 1:]: t[self.lose[0]] = self.lose[1]
            row = dict(phase=p, pc=s.pc, **t, rd_we=0, mem_read=0, mem_write=0, pc_we=0)
            if p == "M" and c == "LOAD" and t["exec"] % SIZE[n] == 0: row["mem_read"] = 1
            if p == "C": out = self.final(w, d, c, early); row.update(out)
            yield row
            if p == "F": t.update(valid=1, instr=w, instr_pc=s.pc)
            if p == "D": t.update(a=s.x[w >> 15 & 31], b=s.x[w >> 20 & 31], imm=None if early or c == "OP" else sx(w >> 20, 12) % M if OPS[n][0] == "SH" else u32(d["imm"]))
            if p == "X":
                a, b, imm, pc = t["a"], t["b"], t["imm"], t["instr_pc"]; cond = 0
                if c == "OP": v = ALU[n](a, b)
                elif c == "OP-IMM": v = ALU[{"sltiu": "sltu"}.get(n, n[:-1])](a, imm)
                elif c == "LUI": v = None
                elif c == "AUIPC": v = pc + imm
                elif c == "BRANCH": cond = int(TAKEN[n](a, b)); v = pc + imm if cond else pc + 4
                elif c == "JAL": cond = 1; v = pc + imm
                elif c == "JALR": cond = 1; v = (a + imm) & ~1
                else: v = a + imm
                t.update(exec=None if v is None else u32(v), cond=cond)
            if p == "M" and row["mem_read"]: t["mdr"] = s.load(t["exec"] & ~3, 4)
            if p == "C": self.commit(out); t["valid"] = 0
    def final(self, w, d, c, early):
        """Status and candidates at the commit gate, from the temporary registers only."""
        t = self.t; n = d["name"]; o = dict(status=d["status"], rd_we=0, rd=0, rd_data=0, mem_write=0, mem_addr=0, mem_wstrb=0, mem_wdata=0, next_pc=t["instr_pc"])
        if early: return o
        if c in ("LOAD", "STORE") and t["exec"] % SIZE[n]: return dict(o, status="access_misaligned")
        if t["cond"] and t["exec"] % 4: return dict(o, status="target_misaligned")
        o["next_pc"] = t["exec"] if t["cond"] else u32(t["instr_pc"] + 4); o["pc_we"] = 1; off = t["exec"] % 4 if t["exec"] is not None else 0
        if c == "STORE": k = SIZE[n]; return dict(o, mem_write=1, mem_addr=t["exec"] & ~3, mem_wstrb=((1 << k) - 1) << off, mem_wdata=(t["b"] % 256 ** k) << 8 * off)
        if c == "BRANCH": return o
        if c == "LOAD": k = SIZE[n]; v = (t["mdr"] >> 8 * off) % 256 ** k; v = sx(v, 8 * k) if n in ("lb", "lh") else v; o["mem_addr"] = t["exec"] & ~3
        else: v = t["imm"] if c == "LUI" else t["instr_pc"] + 4 if c in ("JAL", "JALR") else t["exec"]
        if d["rd"]: o.update(rd_we=1, rd=d["rd"], rd_data=u32(v))
        return o
    def commit(self, o):
        s = self.s
        if o["status"] != "supported": return
        if o["mem_write"]:
            for i in range(4):
                if o["mem_wstrb"] >> i & 1: s.b[u32(o["mem_addr"] + i)] = o["mem_wdata"] >> 8 * i & 255
        if o["rd_we"]: s.x[o["rd"]] = o["rd_data"]
        s.pc = o["next_pc"]

def both(image, regs, mem, rows, pc=0):
    """Run the phase machine for the instructions of a Chapter 11 trace. Yields (oracle row, cycles) and checks the commit against the oracle."""
    m = PhaseMachine(State(pc, regs, mem))
    for q in rows:
        before = m.snapshot(); cyc = []
        for r in m.instruction(image):
            assert m.snapshot() == before, "architectural state changed before the end of COMMIT"; cyc.append(r)
        o = cyc[-1]; bad = [k for k in ("status", "next_pc", "rd_we", "rd", "rd_data", "mem_write", "mem_addr", "mem_wstrb", "mem_wdata") if o[k] != q[k]]
        if max(r["mem_read"] for r in cyc) != q["mem_read"]: bad.append("mem_read")
        assert not bad and m.s.pc == q["next_pc"], (hex(q["pc"]), text(q["instruction"]), bad); yield q, cyc
