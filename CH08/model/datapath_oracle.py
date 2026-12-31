"""Chapter 8 datapath oracle. Routes come from the HDS table; arithmetic, registers and control flow come from the earlier, separately tested oracles."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / p) for p in ("CH04/model", "CH05/model", "CH07/model")]
from alu_model import alu
from regfile_model import RegFile
from control_flow_model import *
from rv32i import I_OPS, OP, OP_IMM, R_OPS, arithmetic, enc_s, enc_u
SEED = 20261231
A_SOURCE = {0: "rs1", 1: "pc"}; B_SOURCE = {0: "rs2", 1: "imm"}; WB_SOURCE = {0: "alu", 1: "link", 2: "imm"}  # project truth, HDS-CH08
KIND = {0: "I", 1: "S", 2: "B", 3: "U", 4: "J"}
def route(rs1, rs2, pc, imm, op, a_sel, b_sel, wb_sel):
    """Every value on the path for one set of controls. An unsupported code gives 0 and illegal."""
    v = dict(rs1=rs1, rs2=rs2, pc=pc, imm=imm, link=(pc + 4) % M)
    a, b = v.get(A_SOURCE.get(a_sel), 0), v[B_SOURCE[b_sel]]; r = alu(op, a, b); v["alu"] = r["result"]
    return dict(a=a, b=b, alu=r["result"], wb=v.get(WB_SOURCE.get(wb_sel), 0), flags=(r["zero"], r["negative"], r["carry"], r["overflow"]),
                illegal=a_sel not in A_SOURCE or wb_sel not in WB_SOURCE or bool(r["illegal"]))
def transact(f, pc, ra1, ra2, rd, imm, op, a_sel, b_sel, wb_sel, we):
    """One datapath transaction on register file f: old sources first, then the write."""
    d1, d2 = f.read_pair(ra1, ra2); r = route(d1 or 0, d2 or 0, pc, imm, op, a_sel, b_sel, wb_sel)
    r.update(d1=d1, d2=d2, commit=bool(we and not r["illegal"])); f.write(r["commit"], rd, r["wb"]); r["after"] = f.read(rd); return r
# controls of one instruction class, derived by hand from the route table (Chapter 9 will generate them)
def ctl(kind=0, op=0, a=0, b=0, wb=0, we=1, cf=None): return dict(kind=kind, op=op, a=a, b=b, wb=wb, we=we, cf=cf)
ROUTE = dict(OP=ctl(), OP_IMM=ctl(b=1), LUI=ctl(kind=3, wb=2), AUIPC=ctl(kind=3, a=1, b=1), JAL=ctl(kind=4, wb=1, cf="jal"), JALR=ctl(wb=1, cf="jalr"), BRANCH=ctl(kind=2, we=0, cf="branch"))
class Machine:
    """Controlled one-cycle slice: PC and registers change together or not at all."""
    def __init__(self): self.f = RegFile(); self.pc = 0
    def step(self, word, c, commit=1):
        q = fields(word); imm = immediate(word, KIND[c["kind"]]) if c["kind"] in KIND else 0; d1, d2 = self.f.read_pair(q["rs1"], q["rs2"]); d1 = d1 or 0; d2 = d2 or 0
        r = route(d1, d2, self.pc, imm, c["op"], c["a"], c["b"], c["wb"]); t = transition(self.pc, d1, d2, imm, q["funct3"], {c["cf"]} - {None})
        bad = r["illegal"] or t["illegal"] or c["kind"] not in KIND; ok = bool(commit) and not bad and not t["misaligned"]
        r.update(pc=self.pc, imm=imm, d1=d1, d2=d2, next=t["next"], link=t["link"], taken=t["taken"], redirect=t["redirect"], misaligned=t["misaligned"], illegal=bad, commit=ok and bool(c["we"]), rd=q["rd"])
        self.f.write(r["commit"], q["rd"], r["wb"]); self.pc = t["next"] if ok else self.pc; r.update(pc_after=self.pc, after=self.f.read(q["rd"])); return r
