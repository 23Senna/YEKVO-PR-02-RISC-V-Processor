import pytest
from datapath_oracle import *
V = dict(rs1=0x11111111, rs2=0x22222222, pc=0x100, imm=0xC)
def test_each_route_has_one_source():
    for a in (0, 1):
        for b in (0, 1):
            for w in (0, 1, 2): r = route(**V, op=0, a_sel=a, b_sel=b, wb_sel=w); assert r["a"] == V[A_SOURCE[a]] and r["b"] == V[B_SOURCE[b]] and r["wb"] == {0: r["alu"], 1: 0x104, 2: 0xC}[w] and not r["illegal"]
@pytest.mark.parametrize("a,w", [(2, 0), (3, 0), (0, 3), (3, 3)])
def test_invalid(a, w): f = RegFile(); f.write(1, 7, 5); r = transact(f, 0, 0, 0, 7, 9, 0, a, 1, w, 1); assert r["illegal"] and not r["commit"] and f.read(7) == 5
def test_book_values():
    f = RegFile(); f.write(1, 5, 7); f.write(1, 12, 11)
    assert transact(f, 0, 5, 12, 7, 0, 0, 0, 0, 0, 1)["after"] == 18 and transact(f, 0, 5, 12, 7, 12, 0, 0, 1, 0, 1)["after"] == 19
    assert transact(f, 0x1000, 0, 0, 9, 0x12000, 0, 1, 1, 0, 1)["after"] == 0x13000 and transact(f, 0, 0, 0, 10, 0x12345000, 0, 0, 0, 2, 1)["after"] == 0x12345000 and transact(f, 0x200, 0, 0, 1, 0, 0, 0, 0, 1, 1)["after"] == 0x204
@pytest.mark.parametrize("rd", [5, 12])
def test_alias(rd): f = RegFile(); f.write(1, 5, 7); f.write(1, 12, 11); r = transact(f, 0, 5, 12, rd, 0, 0, 0, 0, 0, 1); assert (r["d1"], r["d2"], r["after"]) == (7, 11, 18)
def test_x0(): f = RegFile(); f.write(1, 5, 7); r = transact(f, 0, 5, 5, 0, 0, 0, 0, 0, 0, 1); assert r["wb"] == 14 and r["after"] == 0
def test_write_disabled(): f = RegFile(); f.write(1, 5, 7); assert transact(f, 0, 5, 5, 5, 0, 0, 0, 0, 0, 0)["after"] == 7
def test_misaligned_jump_keeps_state(): m = Machine(); m.f.write(1, 1, 99); r = m.step(enc_j(6, 1), ROUTE["JAL"]); assert r["misaligned"] and (m.pc, m.f.read(1)) == (0, 99)
