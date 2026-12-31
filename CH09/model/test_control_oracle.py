import pytest
from control_oracle import *
G = lambda c, *k: tuple(c[x] for x in k); ST = ("supported", "deferred", "illegal")
W = dict(add=0x00C283B3, addi=0x00C28393, lui=0x12345537, auipc=0x12345517, jal=0x020000EF, jalr=0x008280E7, beq=0x00C28863, lw=0x00C2A503, sw=0x00C2A823, fence=0x0FF0000F, ecall=0x00000073)
@pytest.mark.parametrize("n,want", [("add", (0,0,0,0,1)), ("addi", (0,0,1,0,1)), ("lui", (3,0,0,2,1)), ("auipc", (3,1,1,0,1)), ("jal", (4,0,0,1,1)), ("jalr", (0,0,0,1,1)), ("beq", (2,0,0,0,0))])
def test_supported(n, want): c = decode(W[n]); assert G(c, "imm_kind", "a_sel", "b_sel", "wb_sel", "rf_we") == want and G(c, *ST) == (1,0,0)
@pytest.mark.parametrize("n", ["lw", "sw", "fence", "ecall"])
def test_deferred(n): c = decode(W[n]); assert G(c, *ST) == (0,1,0) and not c["rf_we"]
@pytest.mark.parametrize("w", [0x02C283B3, 0x40001013, 0x00829067 | 0x1000, 0x00C2A863, 0, 0xFFFFFFFF])
def test_illegal(w): c = decode(w); assert G(c, *ST) == (0,0,1) and not any(G(c, "rf_we", "branch", "jal", "jalr"))
def test_every_input_has_one_status(): assert all(sum(G(control(o, f, v, i, 5), *ST)) == 1 and (control(o, f, v, i, 5)["supported"] or not control(o, f, v, i, 5)["rf_we"]) for o in range(128) for f in range(8) for v in (0,1) for i in (0,1))
def test_alu_codes(): assert [decode(enc_r(*v[:2], 1, 2, 3))["alu_op"] for v in R_OPS.values()] == [v[2] for v in R_OPS.values()]
def test_program():
    m, out = run_program(); assert [m.f.read(i) for i in range(1, 11)] == [0x10005, 3, 0x10008, 1, 0x14, 9, 0x24, 0x24, 0x38, None] and m.pc == 0x3C and out[-1][2]["control"]["deferred"]
