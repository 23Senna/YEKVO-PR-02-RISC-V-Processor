"""Independent whole-core reference model: one call of step() is one architectural transition.
It knows the instruction meaning and the project stop policy. It does not know modules, selectors or clock timing."""
from isa import *
STATUS = ("supported", "deferred", "illegal", "access_misaligned", "target_misaligned")
SCHEMA = ("program", "cycle", "pc", "instruction", "status", "next_pc", "rd_we", "rd", "rd_data", "mem_read", "mem_write", "mem_addr", "mem_wstrb", "mem_wdata")
ALU = {"add": lambda a, b: a + b, "sub": lambda a, b: a - b, "sll": lambda a, b: a << (b % 32), "slt": lambda a, b: int(s32(a) < s32(b)), "sltu": lambda a, b: int(a < b), "xor": lambda a, b: a ^ b, "srl": lambda a, b: a >> (b % 32), "sra": lambda a, b: s32(a) >> (b % 32), "or": lambda a, b: a | b, "and": lambda a, b: a & b}
TAKEN = {"beq": lambda a, b: a == b, "bne": lambda a, b: a != b, "blt": lambda a, b: s32(a) < s32(b), "bge": lambda a, b: s32(a) >= s32(b), "bltu": lambda a, b: a < b, "bgeu": lambda a, b: a >= b}

class State:
    """pc, x0 to x31 and a byte-addressed little-endian memory."""
    def __init__(self, pc=0, x=None, words=None):
        self.pc = pc; self.x = [0] * 32; self.b = {}
        for i, v in (x or {}).items(): self.x[i] = u32(v) if i else 0
        for a, w in (words or {}).items(): self.store(a, w, 4)
    def load(self, a, n): return sum(self.b.get(u32(a + i), 0) << 8 * i for i in range(n))
    def store(self, a, v, n):
        for i in range(n): self.b[u32(a + i)] = v >> 8 * i & 255
    def words(self): return {a: self.load(a, 4) for a in sorted({k & ~3 for k in self.b})}

def step(s, w):
    """Change s by one instruction and return the observable row. A status other than supported changes nothing."""
    d = decode(w); n = d["name"]; r = dict(pc=s.pc, instruction=w, status=d["status"], next_pc=s.pc, rd_we=0, rd=0, rd_data=0, mem_read=0, mem_write=0, mem_addr=0, mem_wstrb=0, mem_wdata=0, name=n, decoded=d, taken=None, ea=None)
    if d["status"] != "supported": return r
    a, b, imm = s.x[d["rs1"]], s.x[d["rs2"]], d["imm"]; c = CLASS[n]; nxt = u32(s.pc + 4); val = None; r.update(rs1_data=a, rs2_data=b)
    if c == "OP": val = ALU[n](a, b)
    elif c == "OP-IMM": val = ALU[{"sltiu": "sltu"}.get(n, n[:-1])](a, u32(imm))
    elif c == "LUI": val = imm
    elif c == "AUIPC": val = s.pc + imm
    elif c == "BRANCH": r["taken"] = TAKEN[n](a, b); nxt = u32(s.pc + imm) if r["taken"] else nxt
    elif c == "JAL": val = nxt; nxt = u32(s.pc + imm)
    elif c == "JALR": val = nxt; nxt = u32(a + imm) & ~1
    else:
        ea = u32(a + imm); k = SIZE[n]; r["ea"] = ea
        if ea % k: r["status"] = "access_misaligned"; return r
        r["mem_addr"] = ea & ~3
        if c == "LOAD": v = s.load(ea, k); val = v - (1 << 8 * k) if n in ("lb", "lh") and v >> (8 * k - 1) else v; r["mem_read"] = 1
        else: o = ea % 4; r.update(mem_write=1, mem_wstrb=((1 << k) - 1) << o, mem_wdata=(b & ((1 << 8 * k) - 1)) << 8 * o); s.store(ea, b, k)
    if nxt % 4: r.update(status="target_misaligned", target=nxt); return r
    if val is not None and d["rd"]: s.x[d["rd"]] = u32(val); r.update(rd_we=1, rd=d["rd"], rd_data=u32(val))
    s.pc = r["next_pc"] = nxt; return r

def run(image, steps=10000, state=None, stop_extra=0, terminal=None):
    """Execute a program image {address: word}. Ends after stop_extra more rows at an unhandled status, at the terminal PC or after the step limit."""
    s = state or State(); rows = []
    while len(rows) < steps and s.pc != terminal:
        r = step(s, image.get(s.pc, 0)); rows.append(r)
        if r["status"] != "supported":
            if stop_extra == 0: break
            stop_extra -= 1
    return s, rows

def row_text(name, i, r):
    """One CSV row in the trace schema."""
    return [name, i, f"{r['pc']:08x}", f"{r['instruction']:08x}", r["status"], f"{r['next_pc']:08x}", r["rd_we"], r["rd"], f"{r['rd_data']:08x}", r["mem_read"], r["mem_write"], f"{r['mem_addr']:08x}", f"{r['mem_wstrb']:04b}", f"{r['mem_wdata']:08x}"]
