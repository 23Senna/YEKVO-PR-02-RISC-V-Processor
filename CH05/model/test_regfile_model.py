import pytest
from regfile_model import RegFile
@pytest.mark.parametrize("i", range(32))
def test_each_index(i): f = RegFile(); f.write(1, i, 0x1000 + i); assert f.read(i) == (0x1000 + i if i else 0) and all(f.read(j) is None for j in range(1, 32) if j != i)
def test_pair_and_enable(): f = RegFile(); f.write(1, 5, 1); f.write(1, 12, 2); f.write(0, 5, 9); assert f.read_pair(5, 12) == (1, 2) and f.read_pair(5, 5) == (1, 1)
def test_x0_not_stored(): f = RegFile(); f.write(1, 0, 0xDEADBEEF); assert f.read(0) == 0 and 0 not in f.x
def test_range():
    with pytest.raises(ValueError): RegFile().read(32)
