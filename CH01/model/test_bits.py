import pytest
from bits import *
def test_minus13(): assert to_bits(-13, 8) == "11110011" and as_signed(0xF3, 8) == -13
@pytest.mark.parametrize("w", range(1, 11))
def test_signed_round_trip(w): assert sorted(as_signed(p, w) for p in range(1 << w)) == list(range(-(1 << (w - 1)), 1 << (w - 1)))
def test_wrap(): assert as_unsigned(15 + 1, 4) == 0 and as_signed(7 + 1, 4) == -8
def test_bad_width():
    with pytest.raises(ValueError): mask(0)
    with pytest.raises(ValueError): truth_table(lambda a, b: a & b, ["a"])
def test_field_cover():
    with pytest.raises(ValueError): rebuild([(0, 6, 0)])
@pytest.mark.parametrize("h", ["003100B3", "FFF28293", "00000013", "DEADBEEF"])
def test_inspector(h): assert inspect(h)["rebuilt"] == "0x" + h
