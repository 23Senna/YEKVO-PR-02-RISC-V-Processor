"""Chapter 10 memory oracle. Memory is a set of single bytes; words exist only when bytes are joined, lowest address first (little-endian).
Control and non-memory behaviour come from the Chapter 9 oracle."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH09/model"))
from control_oracle import *
SEED = 20261231; SIZE = 4096
LOADS = {0: ("LB", 1, True), 1: ("LH", 2, True), 2: ("LW", 4, True), 4: ("LBU", 1, False), 5: ("LHU", 2, False)}; STORES = {0: ("SB", 1), 1: ("SH", 2), 2: ("SW", 4)}
CODE = {1: 0, 2: 1, 4: 2}; L, S = FAMILY["LOAD"], FAMILY["STORE"]
def mem_decode(opcode, f3):
    """name, bytes, signed, and the seven decoder outputs in port order."""
    t = LOADS.get(f3) if opcode == L else STORES.get(f3) if opcode == S else None; n = t[1] if t else 0; signed_ = bool(opcode == L and t and t[2])
    return dict(name=t[0] if t else None, bytes=n, signed=signed_, load=int(opcode == L), store=int(opcode == S), size=CODE.get(n, 0), unsigned=int(opcode == L and t is not None and not signed_), supported=int(t is not None), illegal=int(opcode in (L, S) and t is None))
def extend(data, signed_):
    """Join bytes, lowest address first, then extend to 32 bits."""
    v = sum(x * 256 ** i for i, x in enumerate(data)); top = 256 ** len(data); return (v - top if signed_ and v >= top // 2 else v) % M
def lanes(ea, value, n):
    """Write data and byte strobes on the aligned 32-bit port."""
    q = [(ea % 4 + i, value // 256 ** i % 256) for i in range(n)]; return sum(x * 256 ** p for p, x in q) % M, sum(2 ** p for p, _ in q) % 16
class ByteMemory:
    def __init__(self, words=()): self.b = {4 * i + k: w // 256 ** k % 256 for i, w in enumerate(words) for k in range(4)}
    def read(self, a, n): return [self.b.get((a + i) % SIZE, 0) for i in range(n)]
    def write(self, a, v, n):
        for i in range(n): self.b[(a + i) % SIZE] = v // 256 ** i % 256
    def word(self, a): return extend(self.read(a - a % 4, 4), False)
class MemCore(Core):
    """Chapter 9 core plus loads and stores. A misaligned access changes nothing and the PC stays."""
    def __init__(self, words=()): super().__init__(); self.m = ByteMemory(words)
    def step(self, word, run=1):
        f = fields(word); d = mem_decode(f["opcode"], f["funct3"]); pc = self.pc; q = super().step(word, run); c = q["control"]
        q.update(name=d["name"], read=0, write=0, addr=0, wdata=0, wstrb=0, rdata=0, load=0, status=[c["supported"], c["deferred"], c["illegal"], 0], loadc=0)
        if d["illegal"]: q["status"] = [0, 0, 1, 0]
        if d["supported"]:
            ea = (q["d1"] + q["imm"]) % M; ok = ea % d["bytes"] == 0; q.update(alu=ea, addr=ea - ea % 4, status=[int(ok), 0, 0, int(not ok)])
            if ok and run:
                q["rdata"] = self.m.word(ea) if d["load"] else 0
                if d["load"]: q.update(read=1, load=extend(self.m.read(ea, d["bytes"]), d["signed"]), commit=True, loadc=1); q["wb"] = q["load"]; self.f.write(1, q["rd"], q["wb"])
                else: q.update(write=1, commit=False); q["wdata"], q["wstrb"] = lanes(ea, q["d2"], d["bytes"]); self.m.write(ea, q["d2"], d["bytes"])
                self.pc = (pc + 4) % M
            q.update(pc_after=self.pc, after=self.f.read(q["rd"]))
        q["memory"] = self.m.word(q["addr"]); return q
def lx(name, rd, imm, rs1): return enc_i(imm, rs1, next(k for k, v in LOADS.items() if v[0] == name), rd, L)
def sx(name, rs2, imm, rs1): return enc_s(imm, rs2, rs1, next(k for k, v in STORES.items() if v[0] == name))
A0 = lambda imm, rs1, rd: enc_i(imm, rs1, 0, rd)
INITIAL = [0] * 64 + [0x11223344, 0]
MINI = [("addi x5,x0,0x100", A0(0x100, 0, 5)), ("addi x6,x0,-128", A0(-128, 0, 6)), ("lui x3,0xA1B2C", enc_u(0xA1B2C, 3)), ("addi x3,x3,0x3D4", A0(0x3D4, 3, 3)), ("sb x6,1(x5)", sx("SB", 6, 1, 5)), ("lbu x7,1(x5)", lx("LBU", 7, 1, 5)), ("lb x8,1(x5)", lx("LB", 8, 1, 5)), ("addi x9,x0,0x34", A0(0x34, 0, 9)),
        ("sh x9,2(x5)", sx("SH", 9, 2, 5)), ("lhu x10,2(x5)", lx("LHU", 10, 2, 5)), ("sw x3,4(x5)", sx("SW", 3, 4, 5)), ("lw x11,4(x5)", lx("LW", 11, 4, 5)), ("lh x12,4(x5)", lx("LH", 12, 4, 5)), ("lw x0,4(x5)", lx("LW", 0, 4, 5)), ("lw x14,2(x5)", lx("LW", 14, 2, 5))]
def run_mini(extra=0):
    m = MemCore(INITIAL); out = []
    while extra >= 0: t, w = MINI[m.pc // 4]; q = m.step(w); out.append((t, w, q)); extra -= q["status"][3]
    return m, out
BASES = (28, 29, 30, 31)                                                                   # address registers of the random streams
def random_access(r, aligned=None):
    """One random legal load or store near a base register. aligned=True needs base registers that are multiples of 4."""
    b = r.choice(BASES); n = r.choice([v[0] for v in LOADS.values()] + ["SB", "SH", "SW", "SB", "SH", "SW"]); size = {**{v[0]: v[1] for v in LOADS.values()}, **{v[0]: v[1] for v in STORES.values()}}[n]; imm = r.randrange(-24, 24)
    if aligned or r.random() < .8: imm -= imm % size
    return lx(n, r.randrange(28), imm, b) if n[0] == "L" else sx(n, r.randrange(32), imm, b)
