import pytest
from rv32i import *
HAND = {0x00C283B3: enc_r(0,0,7,5,12), 0x40C283B3: enc_r(0,32,7,5,12), 0x7FF00293: enc_i(2047,0,0,5), 0x80000293: enc_i(-2048,0,0,5), 0xFFF30293: enc_i(-1,6,0,5), 0x00C2A423: enc_s(8,12,5,2),
        0x00C28863: enc_b(16,12,5,0), 0x123453B7: enc_u(0x12345,7), 0x001000EF: enc_j(2048,1), 0x4045D513: enc_i(32*32+4,11,5,10)}
@pytest.mark.parametrize("w", HAND)
def test_hand_encodings(w): assert HAND[w] == w
def test_fields(): assert fields(0x00C283B3) == dict(opcode=0x33, rd=7, funct3=0, rs1=5, rs2=12, funct7=0)
def test_every_i_s_immediate():
    for v in range(-2048, 2048): assert signed(immediate(enc_i(v,1,0,2), "I")) == v == signed(immediate(enc_s(v,1,2,2), "S"))
def test_every_b_immediate():
    for v in range(-4096, 4096, 2): assert signed(immediate(enc_b(v,1,2,0), "B")) == v
def test_j_u():
    for v in range(-2**20, 2**20, 254): assert signed(immediate(enc_j(v,1), "J")) == v
    assert immediate(enc_u(0xFFFFF, 1), "U") == 0xFFFFF000
def test_legal_counts(): assert sum(arithmetic(OP,a,c)[2] for a in range(8) for c in range(128)) == 10 and sum(arithmetic(OP_IMM,a,c)[2] for a in range(8) for c in range(128)) == 6*128 + 3
def test_no_subi(): assert all(arithmetic(OP_IMM,0,c) == (0,1,1,0) for c in range(128))
@pytest.mark.parametrize("n", [n for n in FAMILY if n not in ("OP", "OP_IMM")])
def test_other_families(n): assert arithmetic(FAMILY[n],0,0) == (0,0,0,0)
