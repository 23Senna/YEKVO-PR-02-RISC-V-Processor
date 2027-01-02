import pytest
from programs16 import *
S = suites16(); ALL = [(k, n) for k in ("golden", "isa", "owners", "boundary", "cases", "campaign", "old_store", "old_far") for n in S[k]] + [(k, n) for k in ("flow", "flow_gaps", "old15", "dense", "old14", "bulk") for n in list(S[k])[:50]]
W = {(k, n): simulate16(S[k][n][0], *S[k][n][4:6]) for k, n in ALL}
def test_value_model_equals_both_oracles(): bad = [(k, n) for k, n in ALL if first_failures16(S[k][n], None)]; assert not bad and len(ALL) > 600
def test_only_accepted_instructions_commit():
    for (k, n), w in W.items(): assert [c["stages"][4] for c in w if c["stages"][4] is not None] == list(range(len(S[k][n][4]))), n
def test_every_wrong_path_instruction_is_removed():
    for (k, n), w in W.items():
        t = ledger(S[k][n][0], S[k][n][4], w); assert all(ok == (own is None) for _, _, ok, own, _ in t), n
def test_wrong_path_never_reaches_mem():
    for w in W.values(): assert all(c["stages"][i] is None or c["stages"][i] >= 0 for c in w for i in (3, 4))
def test_cycles():
    """instructions + 4 + stalls + 2 for each redirect and 3 for each stop that has a next instruction. A stall in the cycle of a stop costs nothing. Only without empty slots at the input."""
    for (k, n), w in W.items():
        if k == "flow_gaps" or n.startswith("gap_"): continue
        rows = S[k][n][4]; extra = sum(2 if moves_pc(q) else 3 if q["status"] != "supported" else 0 for q in rows[:-1]); assert len(w) - 1 == len(rows) + 4 + sum(c["stall"] and not c["stop"] for c in w) + extra, n
def test_redirect_and_stall_never_together(): assert not any(c["redirect"] and c["stall"] for w in W.values() for c in w) and any(c["stop"] and c["stall"] for w in W.values() for c in w)
def test_golden():
    w = W["golden", "golden"]; assert len(w) - 1 == 8 and [address(t) for t in w[2]["dead"]] == [8, 4] and w[3]["stages"][0] == 1 and (S["golden"]["golden"][6].x[6], S["golden"]["golden"][6].x[7], S["golden"]["golden"][6].x[8]) == (0x666, 7, 0x888)
@pytest.mark.parametrize("n,cyc,stall,turn,dead", (("ISA16-001", 8, 0, 1, 2), ("ISA16-002", 8, 0, 0, 0), ("ISA16-003", 8, 0, 1, 2), ("ISA16-004", 8, 0, 1, 2), ("ISA16-005a", 9, 0, 1, 2), ("ISA16-005b", 10, 1, 1, 2)))
def test_isa(n, cyc, stall, turn, dead): w = W["isa", n]; assert (len(w) - 1, sum(c["stall"] for c in w), sum(c["redirect"] for c in w), sum(len(c["dead"]) for c in w)) == (cyc, stall, turn, dead)
def test_isa_results(): x = lambda n: S["isa"][n][6].x; assert (x("ISA16-002")[6], x("ISA16-002")[8]) == (99, 88) and x("ISA16-003")[6] == 0x80FF7F01 and (x("ISA16-004")[1], x("ISA16-004")[7]) == (4, 7) and S["isa"]["ISA16-003"][6].words()[0x80] == 0x80FF7F01
def test_every_defect_is_seen():
    for d in DEFECTS16: assert any(first_failures16(p, d) for p in S["campaign"].values()), d
def test_target_three_ahead_hides_a_wrong_pc(): assert not first_failures16(S["golden"]["golden"], DEFECTS16[2]) and first_failures16(S["campaign"]["distance_4"], DEFECTS16[2])
def test_same_seed_same_program(): assert flow_program(7) == flow_program(7) != flow_program(8)
