import pytest
from memory_model import *
@pytest.mark.parametrize("data,s,want", [([0x7F], 1, 0x7F), ([0x80], 1, 0xFFFFFF80), ([0x80], 0, 0x80), ([0, 0x80], 1, 0xFFFF8000), ([0, 0x80], 0, 0x8000), ([0xEF, 0xCD, 0xAB, 0x89], 1, 0x89ABCDEF)])
def test_extend(data, s, want): assert extend(data, s) == want
@pytest.mark.parametrize("ea,n,want", [(0, 1, (0xD4, 1)), (1, 1, (0xD400, 2)), (2, 1, (0xD40000, 4)), (3, 1, (0xD4000000, 8)), (0, 2, (0xC3D4, 3)), (2, 2, (0xC3D40000, 12)), (0, 4, (0xA1B2C3D4, 15))])
def test_lanes(ea, n, want): assert lanes(ea, 0xA1B2C3D4, n) == want
def test_little_endian(): m = ByteMemory(); m.write(0, 0x11223344, 4); assert m.read(0, 4) == [0x44, 0x33, 0x22, 0x11] and m.word(0) == 0x11223344
def test_legal_functions(): assert [f for f in range(8) if mem_decode(L, f)["supported"]] == [0, 1, 2, 4, 5] and [f for f in range(8) if mem_decode(S, f)["supported"]] == [0, 1, 2] and not any(mem_decode(0x33, f)["illegal"] for f in range(8))
def test_mini():
    m, out = run_mini(); r = [m.f.read(i) for i in range(3, 15)]
    assert r == [0xA1B2C3D4, None, 0x100, 0xFFFFFF80, 0x80, 0xFFFFFF80, 0x34, 0x34, 0xA1B2C3D4, 0xFFFFC3D4, None, None] and m.m.word(0x100) == 0x00348044 and m.m.word(0x104) == 0xA1B2C3D4 and m.pc == 0x38 and out[-2][2]["read"] == 1 and m.f.read(0) == 0
def test_misaligned_changes_nothing():
    m = MemCore([5, 6]); m.f.write(1, 5, 1); [m.step(w) for w in (lx("LW", 7, 0, 5), sx("SW", 5, 0, 5), lx("LH", 7, 0, 5), sx("SH", 5, 0, 5))]; assert m.pc == 0 and m.f.read(7) is None and (m.m.word(0), m.m.word(4)) == (5, 6)
def test_non_memory_equals_chapter_9():
    _, _, out = random_program(500); m = MemCore(); assert all((q := m.step(w))["pc_after"] == p["pc_after"] and q["wb"] == p["wb"] and q["commit"] == p["commit"] for w, p in out)
