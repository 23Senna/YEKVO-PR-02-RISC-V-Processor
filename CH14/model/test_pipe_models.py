import pytest
from programs14 import *
S = inside(); ALL = [(k, n) for k in ("golden", "directed", "boundary", "isa", "campaign", "old", "old_far", "seeds") for n in S[k]] + [("bulk", f"seed_{SEED + i}") for i in range(40)] + [("free", f"free_{i}") for i in range(40)] + [("free_idle", f"idle_{i}") for i in range(20)]
def test_all_programs_inside_profile():
    for P in S.values():
        for n, p in P.items(): assert not violations(p[4], p[5]), n
@pytest.mark.parametrize("k,n", ALL)
def test_pipe_model_equals_oracle(k, n): assert first_failures(S[k][n][:6], None) == {}
@pytest.mark.parametrize("n", (1, 2, 5, 20))
def test_cycles(n): o = occupancy(list(range(n))); assert len(o) == n + 4 and [t for _, t in commit_cycles(o)] == list(range(n)) and commit_cycles(o)[0][0] == 4
def test_golden_schedule(): assert [r.index(0) for r in occupancy([0, 1, 2])[:5]] == [0, 1, 2, 3, 4]
def test_limits():
    im, g, m, pc, rows, sl, s = S["boundary"]["limit_raw"]; assert sl == [0, 1, 2, 3, 4] and violations(rows, sl) == []
    assert violations(rows, [0, 1, 2, 2, 3])[0][:5] == ("RAW", 0, 4, 3, 4)
    p = S["boundary"]["limit_mem"]; assert violations(p[4], [0, 1, 2]) == [] and violations([p[4][0], p[4][2]], [0, 1])[0][0] == "MEM"
@pytest.mark.parametrize("n,kind,ch", (("ISA14-004", "RAW", 15), ("load_use", "RAW", 15), ("store_load", "MEM", 15), ("ISA14-005", "FLOW", 16), ("after_ecall", "FLOW", 16)))
def test_outside_is_flagged(n, kind, ch):
    im = assemble(OUTSIDE[n][0]); s, rows = run(im, 50, State(0, R0, MEM0), 1, max(im) + 4); v = violations(rows, list(range(len(rows)))); assert v and (v[0][0], v[0][5]) == (kind, ch)
@pytest.mark.parametrize("seed", range(1, 6))
def test_generator_and_one_violation(seed):
    L, g = hazard_free_program(seed); p = make(L, g, {}); assert p[5] == list(range(len(L))); i = next(i for i in range(1, len(L)) if p[4][i - 1]["rd_we"]); L[i] = f"add x1,x{p[4][i - 1]['rd']},x0"; q = make(L, g, {}, slots=p[5]); assert ("RAW", i - 1, i, 1, 4, 15) in violations(q[4], q[5])
def test_same_seed_same_program(): assert hazard_free_program(7) == hazard_free_program(7) != hazard_free_program(8)
def test_every_defect_is_seen():
    for d in DEFECTS[1:]: assert any(first_failures(p[:6], d) for p in S["campaign"].values()), d
def test_reset_clears(): 
    for d in (None, DEFECTS[0]): p = Pipe(assemble(FILL), State(0, R0), d); [p.cycle(True) for _ in range(5)]; p.reset(); assert [x["v"] for x in p.l] == [int(d is not None), 0, 0, 0]
def test_late_bundle_only_schedule(): r = first_failures(S["campaign"]["golden"][:6], DEFECTS[10]); assert "schedule" in r and "architecture" not in r
