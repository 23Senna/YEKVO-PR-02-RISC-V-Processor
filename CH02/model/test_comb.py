import pytest
from comb import *
def test_mux(): assert [mux([10, 11, 12], s) for s in range(4)] == [(10, 0), (11, 0), (12, 0), (0, 1)]
def test_decoder():
    for i in range(32): assert sum(decoder(i, 1)) == 1 and decoder(i, 1)[i] == 1 and sum(decoder(i, 0)) == 0
def test_compare_book_table(): assert [compare(a, b)[1:] for a, b in ((2, 1), (0xFFFFFFFF, 0), (0x80000000, 0x7FFFFFFF), (0, 0))] == [(0, 0), (0, 1), (0, 1), (0, 0)]
def test_route(): assert [route(0x003100B3, s)[0] for s in range(4)] == [2, 3, 1, 0]
def test_cycle():
    with pytest.raises(ValueError): critical_path({"a": 1, "b": 1}, {"a": ["b"], "b": ["a"]})
