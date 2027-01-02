import pytest
from programs15 import *
S = inside(); ALL = [(k, n) for k in ("golden", "matrix", "boundary", "store", "isa", "campaign", "old14", "old_far") for n in S[k]] + [(k, n) for k in ("dense", "dense_idle", "bulk") for n in list(S[k])[:60]]
def test_value_model_equals_both_oracles():
    bad = [(k, n) for k, n in ALL if first_failures(S[k][n][:6], None)]; assert not bad and len(ALL) > 1000
def test_only_control_hazards_remain():
    for P in S.values():
        for n, p in P.items(): assert not [v for v in violations(p[4], p[5]) if v[0] == "FLOW"], n
@pytest.mark.parametrize("n,cyc,stalls", (("golden", 6, 0), ("priority", 7, 0)))
def test_golden(n, cyc, stalls):
    w = simulate(*S["golden"][n][4:6]); assert len(w) - 1 == cyc and sum(c["stall"] for c in w) == stalls
def test_golden_sources(): w = simulate(*S["golden"]["golden"][4:6]); assert w[3]["stages"][2] == 1 and w[3]["ex"][0] == (EX_MEM, 0) and S["golden"]["golden"][6].x[6] == 14
def test_priority_sources(): w = simulate(*S["golden"]["priority"][4:6]); assert w[4]["ex"][0] == (EX_MEM, 1)
def test_load_use(): w = simulate(*S["isa"]["ISA15-003"][4:6]); assert [c["stall"] for c in w].index(True) == 2 and sum(c["stall"] for c in w) == 1 and w[4]["ex"][0] == (MEM_WB, 0) and len(w) - 1 == 8
def test_stall_only_after_load():
    for k in ("matrix", "dense", "dense_idle", "bulk"):
        for n, p in list(S[k].items())[:200]:
            for c in simulate(*p[4:6]):
                if c["stall"]: e = c["stages"][2]; assert is_load(p[4][e]) and p[4][e]["rd"] in reads(p[4][c["stages"][1]])
def test_no_token_lost():
    for n, p in list(S["dense_idle"].items())[:80]: w = simulate(*p[4:6]); assert [t for _, t in commit_cycles([c["stages"] for c in w])] == list(range(len(p[4])))
def test_x0_and_unused_have_no_owner():
    for n in ("x0_alu", "x0_load", "unused_rs2", "unused_lui"): w = simulate(*S["boundary"][n][4:6]); assert not any(c["stall"] for c in w) and w[3]["ex"][0][0] == RF
def test_every_defect_is_seen():
    for d in DEFECTS: assert any(first_failures(p[:6], d) for p in S["campaign"].values()), d
def test_same_seed_same_program(): assert dependent_program(7) == dependent_program(7) != dependent_program(8)
def test_hand_results():
    x = lambda n: S["isa"][n][6]; assert [x("ISA15-001").x[i] for i in (5, 6, 7, 8)] == [17, 14, 31, 45] and [x("ISA15-002").x[i] for i in (5, 6, 7)] == [3, 6, 9] and [x("ISA15-003").x[i] for i in (5, 6, 7)] == [0x80FF7F01, 0x80FF7F02, 0x01FEFE03]
    assert x("ISA15-004").words()[0x80] == 17 and x("ISA15-004").words()[0x84] == 0x9A110011 == x("ISA15-004").x[7] and (x("ISA15-005").x[6], x("ISA15-005").x[7]) == (0, 7)
