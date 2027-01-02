"""Expected behaviour of the SoC, cycle by cycle, from four independent parts:
the instruction meaning (step model of Chapter 11), the address oracle, the time rule of the Chapter 17 pipeline and a UART frame model. Nothing here uses the RTL."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH17/model"))
from integration import *
from address_oracle import *
BASE = {n: b for n, b, _ in MAP}; SIZE_ = {n: s for n, _, s in MAP}; TXDATA, STATUS_REG = 0, 4
class Uart:
    """Frames by their first cycle. A byte is accepted in cycle c: start bit from c + 1, ten bits of DIV cycles, free again in cycle c + 10 DIV + 1."""
    def __init__(self, div): self.div = div; self.frames = []; self.ignored = 0
    def busy(self, c): return bool(self.frames) and c <= self.frames[-1][0] + 10 * self.div
    def write(self, c, byte):
        if self.busy(c): self.ignored += 1
        else: self.frames.append((c, byte))
    def line(self, c):
        for s, b in self.frames:
            if s < c <= s + 10 * self.div: k = (c - s - 1) // self.div; return 0 if k == 0 else 1 if k == 9 else b >> (k - 1) & 1
        return 1
class SocState(State):
    """The state of the step model with the address oracle in front of the memory."""
    def __init__(self, pc, x, ram, uart, now, wrong=None): super().__init__(pc, x, ram); self.u = uart; self.now = now; self.owner = None; self.wrong = wrong
    def load(self, a, n):
        o = data_owner(a); self.owner = (o, a, 0)
        if o == "RAM": return super().load(a, n)
        return (int(self.u.busy(self.now())) if a & 12 == STATUS_REG else 0) >> 8 * (a % 4) & (1 << 8 * n) - 1 if o == "UART" else 0
    def store(self, a, v, n):
        if not hasattr(self, "u"): return super().store(a, v, n)                     # first values of the RAM
        o = data_owner(a); self.owner = (o, a, 1)
        if o == "RAM": super().store(a, v, n)
        elif o == "UART" and a & 12 == TXDATA and a % 4 == 0: self.u.write(self.now(), v & 255)
def run_soc(image, regs, ram, div=4, limit=200000, tail=0):
    """Runs until the first reported stop, or until the program jumps to itself and the UART is free. Returns rows (with MEM cycle and owner), the UART model and the state."""
    u = Uart(div); t = [4]; s = SocState(0, regs, ram, u, lambda: t[0]); rows = []; prev = None
    while len(rows) < limit:
        w = image.get(s.pc, 0) if region(s.pc) == "ROM" else 0
        if prev is not None:                                                         # time rule: one cycle, one more after a load that is used at once, two more after a taken branch or jump
            d = decode(w); use = [i for k, i in zip(USES.get(CLASS.get(d["name"]), (0, 0)) if d["status"] != "illegal" else (0, 0), (w >> 15 & 31, w >> 20 & 31)) if k]; t[0] += 1 + (bool(prev["mem_read"]) and prev["instruction"] >> 7 & 31 in use and prev["instruction"] >> 7 & 31 > 0) + 2 * moves_pc(prev)
        s.owner = None; q = step(s, w); q["cycle"] = t[0]; q["owner"] = s.owner; rows.append(q); prev = q
        if q["status"] != "supported": break
        if q["next_pc"] == q["pc"] and not u.busy(t[0]) and not tail: break
    return rows, u, s
