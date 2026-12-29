import pytest
from alu_model import *
T = [(0,0xFFFFFFFF,1,0,1,0),(0,0x7FFFFFFF,1,0x80000000,0,1),(1,0x80000000,1,0x7FFFFFFF,1,1),(1,0,1,0xFFFFFFFF,0,0),(1,5,5,0,1,0),(2,0xF0F0F0F0,0xFF00FF00,0xF000F000,0,0),(3,0xF0,0x0F,0xFF,0,0),
     (4,0xFF,0x0F,0xF0,0,0),(5,1,31,0x80000000,0,0),(5,0x80000001,33,2,0,0),(6,0x80000000,31,1,0,0),(7,0x80000000,31,0xFFFFFFFF,0,0),(7,0x7FFFFFFF,31,0,0,0),(8,0xFFFFFFFF,1,1,0,0),(9,0xFFFFFFFF,1,0,0,0)]
@pytest.mark.parametrize("op,a,b,r,c,v", T)
def test_hand_values(op, a, b, r, c, v): m = alu(op, a, b); assert (m["result"], m["carry"], m["overflow"], m["illegal"]) == (r, c, v, 0)
@pytest.mark.parametrize("op", range(10, 16))
def test_illegal(op): assert alu(op, 0xFFFFFFFF, 0xFFFFFFFF) == dict(result=0, zero=1, negative=0, carry=0, overflow=0, illegal=1)
