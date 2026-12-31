import pytest
from control_flow_model import *
T = lambda pc, a, b, imm, f3, *c: transition(pc, a, b, imm % M, f3, set(c))
def pick(r, *k): return tuple(r[x] for x in k)
def test_sequential(): assert pick(T(0x100,0,0,0,0), "next", "redirect") == (0x104, False) and T(0xFFFFFFFC,0,0,0,0)["next"] == 0
def test_beq_back(): assert pick(T(0x100,7,7,-8,0,"branch"), "taken", "next") == (True, 0xF8) and pick(T(0x100,7,8,-8,0,"branch"), "taken", "next") == (False, 0x104)
def test_jal(): assert pick(T(0x200,0,0,0x20,5,"jal"), "next", "link") == (0x220, 0x204)
def test_jalr(): assert pick(T(0x300,0x1001,0,4,0,"jalr"), "next", "link", "misaligned") == (0x1004, 0x304, False)
def test_signedness(): assert branch(M-1,1,4) == (True, False) and branch(M-1,1,6) == (False, False)
@pytest.mark.parametrize("f3", range(8))
def test_opposites(f3):
    if f3 in RELATION: assert all(branch(a,b,f3)[0] != branch(a,b,f3 ^ 1)[0] for a in (0,1,M//2-1,M//2,M-1) for b in (0,1,M//2-1,M//2,M-1))
    else: assert branch(1,1,f3) == (False, True)
def test_illegal():
    for c in (("branch","jal"), ("branch","jalr"), ("jal","jalr"), ("branch","jal","jalr")): r = T(0x40,1,1,8,0,*c); assert r["illegal"] and pick(r, "next", "redirect", "taken") == (0x44, False, False)
    assert all(T(0,0,0,0,f,"jalr")["illegal"] for f in range(1,8))
def test_misaligned(): assert pick(T(0x4C,0,0,6,0,"jal"), "next", "misaligned", "redirect") == (0x52, True, True) and not T(0x4C,1,2,6,0,"branch")["misaligned"]
def test_book_program(): # table 7.8 of the book
    reg = [0]*32; reg[5] = reg[6] = 3; assert [execute(p, w, reg)["next"] for p, w in ((0x100,enc_i(3,0,0,5)), (0x104,enc_i(3,0,0,6)), (0x108,enc_b(8,6,5,0)), (0x110,enc_i(2,0,0,7)))] == [0x104,0x108,0x110,0x114]
