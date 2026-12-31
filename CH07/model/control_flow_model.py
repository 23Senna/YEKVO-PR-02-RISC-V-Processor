"""Chapter 7 control-flow oracle, written from the RV32I text and the HDS with whole-number arithmetic."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH06/model"))
from rv32i import FAMILY, enc_b, enc_i, enc_j, enc_r, fields, immediate
SEED = 20261231; M = 2**32
def sg(x): return x - M if x >= M // 2 else x
RELATION = {0b000: ("BEQ", lambda a, b: a == b), 0b001: ("BNE", lambda a, b: a != b), 0b100: ("BLT", lambda a, b: sg(a) < sg(b)), 0b101: ("BGE", lambda a, b: sg(a) >= sg(b)),
            0b110: ("BLTU", lambda a, b: a < b), 0b111: ("BGEU", lambda a, b: a >= b)}
CLASS = {FAMILY["BRANCH"]: "branch", FAMILY["JAL"]: "jal", FAMILY["JALR"]: "jalr"}
def branch(a, b, f3):
    """(taken, illegal)"""
    return (RELATION[f3][1](a, b), False) if f3 in RELATION else (False, True)
def transition(pc, a, b, imm, f3, classes):
    """classes: the set of requested control-flow classes; empty means an ordinary instruction."""
    follow = (pc + 4) % M; r = dict(next=follow, link=follow, taken=False, redirect=False, misaligned=False, illegal=False)
    if len(classes) > 1 or (classes == {"jalr"} and f3 != 0): r["illegal"] = True; return r
    if classes == {"branch"}:
        r["taken"], r["illegal"] = branch(a, b, f3)
        if not r["taken"]: return r
    if not classes: return r
    goal = ((a if classes == {"jalr"} else pc) + sg(imm)) % M
    if classes == {"jalr"}: goal -= goal % 2
    r.update(next=goal, redirect=True, misaligned=goal % 4 != 0); return r
def execute(pc, word, reg):
    """One presented instruction. reg: list of 32 values. Adds the class, immediate and operands to the result."""
    f = fields(word); c = CLASS.get(f["opcode"]); kind = {"branch": "B", "jal": "J", "jalr": "I"}.get(c)
    a, b = reg[f["rs1"]], reg[f["rs2"]]; imm = immediate(word, kind) if kind else 0
    r = transition(pc, a, b, imm, f["funct3"], {c} - {None}); r.update(cls=c, imm=imm, a=a, b=b, rd=f["rd"])
    r["after"] = pc if r["illegal"] or r["misaligned"] else r["next"]; return r
# the program-order trace of the mini project: address -> (text, word)
N = lambda *a: enc_i(*a)
PROGRAM = {0x00: ("addi_x5,x0,3", enc_i(3, 0, 0, 5)), 0x04: ("addi_x6,x0,3", enc_i(3, 0, 0, 6)), 0x08: ("add_x8,x5,x6", enc_r(0, 0, 8, 5, 6)), 0x0C: ("beq_x5,x6,+8", enc_b(8, 6, 5, 0)), 0x14: ("beq_x5,x7,+8", enc_b(8, 7, 5, 0)),
           0x18: ("jal_x1,+24", enc_j(24, 1)), 0x1C: ("bltu_x10,x11,+8", enc_b(8, 11, 10, 6)), 0x20: ("bge_x11,x10,+8", enc_b(8, 10, 11, 5)), 0x28: ("jalr_x0,1(x12)", enc_i(1, 12, 0, 0, FAMILY["JALR"])),
           0x30: ("blt_x10,x11,+8", enc_b(8, 11, 10, 4)), 0x38: ("bne_x5,x7,-28", enc_b(-28, 7, 5, 1)), 0x44: ("bgeu_x10,x11,+8", enc_b(8, 11, 10, 7)), 0x4C: ("jal_x0,+6", enc_j(6, 0))}
REGS = {5: 3, 6: 3, 7: 4, 10: 0xFFFFFFFF, 11: 1, 12: 0x44}
def program_trace(extra=2):
    reg = [REGS.get(i, 0) for i in range(32)]; pc = 0; out = []
    while extra >= 0:
        t, w = PROGRAM[pc]; r = execute(pc, w, reg); out.append((pc, w, t, r)); pc = r["after"]; extra -= r["misaligned"]
    return out
