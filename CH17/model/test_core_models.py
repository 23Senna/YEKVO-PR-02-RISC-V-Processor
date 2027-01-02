import csv
import pytest
from programs17 import *
S = suites17(); ALL = [(k, n) for k in ("golden", "directed", "chain", "isa", "owners", "boundary", "cases", "campaign", "old_store", "old_far") for n in S[k]] + [(k, n) for k in ("flow", "old15", "dense", "old14", "bulk", "mixed") for n in list(S[k])[:40]]
W = {(k, n): simulate17(S[k][n][0], *S[k][n][4:6]) for k, n in ALL}
def test_value_model_equals_both_models(): assert len(ALL) > 500 and not [(k, n) for k, n in ALL if first_failures17(S[k][n], None)]
def test_golden_result(): x, w = S["golden"]["golden"][6]; assert (x[2], x[3], x[5], x[6], x[7], x[8], w[0]) == (10, 7, 17, 10, 12, 0, 12)
def test_golden_schedule():
    w = W["golden", "golden"]; assert len(w) == 14 and [i for i, c in enumerate(w, 1) if c["redirect"]] == [7] and not any(c["stall"] for c in w) and [address(t) for t in w[6]["dead"]] == [0x18, 0x14]
    f = [(i, *(z[0] for z in c["ex"])) for i, c in enumerate(w, 1) if any(z[0] in (EX_MEM, MEM_WB) for z in c["ex"]) and c["stages"][2] >= 0]; assert [x[0] for x in f] == [5, 6, 7, 11] and f[0][1:] == (MEM_WB, EX_MEM)
def test_every_program_ends_with_one_reported_stop_or_its_own():
    for k, n in ALL: im, _, _, _, rows, c, _ = S[k][n]; assert rows[c - 1]["status"] != "supported" and rows[c - 1]["rd_we"] == 0 and rows[c - 1]["mem_write"] == 0
def test_commits_in_order(): assert all([c["stages"][4] for c in w if c["stages"][4] is not None] == list(range(S[k][n][5])) for (k, n), w in W.items())
def test_request_only_for_accepted_instructions():
    for (k, n), w in W.items():
        rows = S[k][n][4]; a = sum(request(rows[c["stages"][3]])[0] for c in w if c["stages"][3] is not None); assert a == sum(q["mem_read"] or q["mem_write"] for q in rows[:S[k][n][5]]); assert all(c["stages"][3] is None or c["stages"][3] >= 0 for c in w)
def test_store_chain_lanes(): r = [request(q) for q in S["chain"]["store_chain"][4] if q["mem_write"]]; assert [x[3] for x in r] == [8, 15] and r[0][4] == 0xAB000000
def test_commit_mix_has_different_neighbours(): r = [(q["rd"], q["rd_data"]) for q in S["chain"]["commit_mix"][4] if q["rd_we"]]; assert all(a[0] != b[0] and a[1] != b[1] for a, b in zip(r, r[1:])) and len(r) == 7
@pytest.mark.parametrize("d", DEFECTS17[:11])
def test_connection_defect_is_seen(d): assert any(first_failures17(p, d) for p in S["campaign"].values())
def test_expected_file_is_current():
    for q in csv.DictReader(open(Path(__file__).resolve().parents[1] / "expected/mutations.csv")):
        f = {}
        for n, p in S["campaign"].items():
            for c, x in first_failures17(p, q["defect"]).items(): f.setdefault(c, (n, *x))
        assert all((f"{f[c][0]} {f[c][1] + 1} {f[c][3]}" if c in f else "none") == q[c] for c in ORDER17), q["defect"]
def test_same_seed_same_program(): assert flow_program(SEED + 3600) == flow_program(SEED + 3600)
