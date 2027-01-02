import csv
import pytest
from programs18 import *
S = suites18(); ALL = [(k, n) for k in S if k != "boot_real" for n in S[k]]; W = {(k, n): run_soc(*S[k][n]) for k, n in ALL}
def test_ledger(): assert problems(MAP) == [] and len(gaps(MAP)) == 3 and sum(b - a + 1 for a, b in gaps(MAP)) + sum(s for *_, s in MAP) == 1 << 32
@pytest.mark.parametrize("R,n", [([("A", 0, 16), ("B", 12, 16)], 1), ([("A", 0, 16), ("B", 0, 16)], 1), ([("A", 0, 64), ("B", 4, 4), ("C", 8, 4)], 2), ([("A", 2, 16)], 1), ([("A", 0xFFFFFFF0, 32)], 1), ([("A", 0, 16), ("B", 16, 16)], 0)])
def test_problems_are_found(R, n): assert len(problems(R)) == n
def test_region_edges():
    for n, b, s in MAP: assert region(b) == region(b + s - 1) == n and region(b + s) != n and (b == 0 or region(b - 1) != n)
def test_rom_has_no_data_owner(): assert data_owner(0) is None and data_owner(BASE["RAM"]) == "RAM" and data_owner(BASE["UART"]) == "UART"
def test_uart_frame():
    u = Uart(4); u.write(10, 0x55); assert [u.line(c) for c in (10, 11, 14, 15, 19, 47, 50, 51)] == [1, 0, 0, 1, 0, 1, 1, 1] and u.busy(50) and not u.busy(51); u.write(50, 1); assert u.ignored == 1; u.write(51, 0); assert len(u.frames) == 2
def test_boot_text(): assert bytes(b for _, b in W["boot", "boot"][1].frames) == MESSAGE
def test_one_char(): rows, u, s = W["char", "one_char"]; assert u.frames == [(5, 0x55)] and rows[1]["owner"][0] == "UART" and all(w == M18.get(a, 0) for a, w in s.words().items())
def test_only_the_selected_bytes_change():
    for n, be in (("sb_0", 1), ("sb_1", 2), ("sb_2", 4), ("sb_3", 8), ("sh_0", 3), ("sh_2", 12), ("sw", 15)):
        rows, _, s = W["mem", n]; q = rows[0]; old = M18[RAM + 0x80]; new = s.words()[RAM + 0x80]; assert q["mem_wstrb"] == be and all((new >> 8 * i & 255) == ((q["mem_wdata"] if be >> i & 1 else old) >> 8 * i & 255) for i in range(4))
def test_time_rule_equals_the_chapter_17_schedule():
    n = 0
    for (k, x), (rows, u, s) in W.items():
        if k not in ("core", "random") or rows[-1]["status"] == "supported": continue
        w = simulate17(S[k][x][0], rows, len(rows)); at = {c["stages"][4]: i for i, c in enumerate(w, 1) if c["stages"][4] is not None and c["stages"][4] >= 0}; assert [at[i] - 1 for i in range(len(rows))] == [q["cycle"] for q in rows], (k, x); n += 1
    assert n > 500
def test_request_without_owner_has_no_effect():
    for (k, x), (rows, u, s) in W.items():
        for q in rows:
            if q["owner"] and q["owner"][0] is None and q["mem_read"]: assert q["rd_data"] == 0
def test_expected_file_is_current():
    import importlib.util as u; q = u.spec_from_file_location("p18", Path(__file__).with_name("predict_defects.py")); p = u.module_from_spec(q); q.loader.exec_module(p)          # Chapter 17 has a file with the same name
    L = [tuple(x.values()) for x in csv.DictReader(open(Path(__file__).resolve().parents[1] / "expected/mutations.csv"))]; assert L == [(str(i), *map(str, o)) for i, o in enumerate(p.out, 1)]
