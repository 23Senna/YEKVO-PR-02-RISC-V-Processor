"""Hand-written expected values for the phase model, and agreement with the step model."""
import pytest
from phase_model import *
from programs13 import *
from first_divergence import parse, domain
import schedule as sc
def cycles(src, regs=None, mem=None): im = assemble(src); m = PhaseMachine(State(0, regs or {}, mem or {})); return list(m.instruction(im)), m
@pytest.mark.parametrize("src,path", [("add x1,x2,x3", "FDXC"), ("addi x1,x0,1", "FDXC"), ("lui x1,1", "FDXC"), ("auipc x1,1", "FDXC"), ("jal x1,.+8", "FDXC"), ("jalr x1,8(x0)", "FDXC"), ("beq x0,x0,.+8", "FDXC"), ("lw x1,0(x0)", "FDXMC"), ("sw x1,0(x0)", "FDXMC"), ("lw x1,2(x0)", "FDXMC"), ("jal x1,.+6", "FDXC"), ("ecall", "FDC"), (".word 0xFFFFFFFF", "FDC")])
def test_path(src, path): assert "".join(c["phase"] for c in cycles(src)[0]) == path
def test_book_load():  # book 13.1.2
    c, m = cycles("lw x5,0(x10)", {10: 0x2000}, {0x2000: 230}); assert [r["exec"] for r in c] == [0, 0, 0, 0x2000, 0x2000] and [r["mdr"] for r in c] == [0, 0, 0, 0, 230] and [r["mem_read"] for r in c] == [0, 0, 0, 1, 0] and [r["rd_we"] for r in c] == [0, 0, 0, 0, 1] and (m.s.x[5], m.s.pc) == (230, 4)
def test_store_waits():
    im = assemble("sw x1,0(x0)"); m = PhaseMachine(State(0, {1: 7})); seen = [m.s.load(0, 4) for _ in m.instruction(im)]; assert seen == [0] * 5 and m.s.load(0, 4) == 7
def test_branch_candidate():
    c, m = cycles("beq x0,x0,.+8"); assert [r["pc"] for r in c] == [0] * 4 and c[-1]["exec"] == 8 and m.s.pc == 8; c, m = cycles("beq x0,x0,.+6"); assert c[-1]["status"] == "target_misaligned" and m.s.pc == 0
def test_all_programs():
    for n, (im, g, m, rows, s) in table().items(): assert len(list(both(im, g, m, rows))) == len(rows)
def test_controller_table(): assert sc.controller(sc.X, 1, 0, 0)[0] == sc.MEM and sc.controller(sc.MEM, 1, 0, 0)[0] == sc.MEM and sc.controller(6, 0, 0, 0) == (sc.C, (0, 0, 0, 0, 0, 0, 1))
def test_parser():
    d = parse("MISMATCH t=1 program=A instr=0 cycle=2 phase=X field=a expected=5 actual=0"); assert d["phase"] == "X" and domain(d["field"]) == "temporary state" and domain("phase") == "sequencing" and domain("pc") == "architectural effect" and parse("RESULT PASS") is None
