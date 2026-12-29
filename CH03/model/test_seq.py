from seq import *
def test_sample(): assert sample([(3, 1), (12, 0), (14, 1), (22, 0)], [5, 15, 25]) == [1, 1, 0]
def test_period():
    for w in range(2, 9):
        c = 0
        for _ in range(2 ** w): c = count(c, w, 1)
        assert c == 0 and count(2 ** w - 1, w, 0) == 2 ** w - 1 and count(0, w, 1, step=-1) == 2 ** w - 1
def test_sequence():
    s, t = "IDLE", []
    for ev in ({"start": 1}, {}, {"load": 1}, {}, {"execute": 1}, {}): s = sequencer(s, **ev); t.append(s)
    assert t == ["LOAD", "LOAD", "EXECUTE", "EXECUTE", "DONE", "IDLE"]
def test_illegal(): assert sequencer("???", start=1) == "IDLE" and fsm3("???", 1, 1, 1) == "IDLE"
def test_pc(): assert [next_pc(0, 1), next_pc(0), next_pc(4), next_pc(8, branch=0x20)] == [0, 4, 8, 0x20]
