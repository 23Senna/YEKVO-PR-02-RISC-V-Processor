"""Unit tests with hand-written expected values, and agreement with the older oracles of Chapters 9 and 10."""
import importlib.util, random, subprocess, sys
from pathlib import Path
import pytest
from isa import *
from step_model import *
from compose_model import *
from trace_compare import compare
import programs as pg
def one(src, regs=None, mem=None, pc=0): s = State(pc, regs or {}, mem or {}); return step(s, assemble([src])[0]), s
@pytest.mark.parametrize("src,regs,rd,val", [("add x3,x1,x2", {1: M - 1, 2: 1}, 0, 0), ("sub x3,x1,x2", {1: 0, 2: 1}, 3, 0xFFFFFFFF), ("slt x3,x1,x2", {1: 1 << 31, 2: 0}, 3, 1), ("sltu x3,x1,x2", {1: 1 << 31, 2: 0}, 3, 0), ("sltiu x3,x1,-1", {1: 5}, 3, 1),
    ("sra x3,x1,x2", {1: 1 << 31, 2: 33}, 3, 0xC0000000), ("srai x3,x1,4", {1: 1 << 31}, 3, 0xF8000000), ("srli x3,x1,4", {1: 1 << 31}, 3, 0x08000000), ("slli x3,x1,31", {1: 3}, 3, 1 << 31), ("lui x3,0xFFFFF", {}, 3, 0xFFFFF000), ("andi x3,x1,-16", {1: 0xFF}, 3, 0xF0)])
def test_values(src, regs, rd, val):
    r, s = one(src, regs); assert s.x[3] == val and s.pc == 4 and r["rd_we"] == 1
def test_auipc_and_links():
    assert one("auipc x3,1", pc=0x10)[1].x[3] == 0x1010; r, s = one("jal x3,.-8", pc=0x20); assert (s.pc, s.x[3]) == (0x18, 0x24); r, s = one("jalr x1,1(x1)", {1: 0x80}); assert (s.pc, s.x[1]) == (0x80, 4)
def test_memory():
    r, s = one("sb x2,1(x1)", {1: 0x40, 2: 0xABCDEF80}, {0x40: 0x11223344}); assert s.load(0x40, 4) == 0x11228044 and (r["mem_addr"], r["mem_wstrb"], r["mem_wdata"]) == (0x40, 2, 0x8000)
    assert one("lb x3,1(x1)", {1: 0x40}, {0x40: 0x8000})[1].x[3] == 0xFFFFFF80 and one("lhu x3,2(x1)", {1: 0x40}, {0x40: 0x80010000})[1].x[3] == 0x8001
    r, s = one("lw x0,0(x1)", {1: 0x40}, {0x40: 7}); assert r["mem_read"] == 1 and r["rd_we"] == 0 and s.x[0] == 0
@pytest.mark.parametrize("name", list(pg.STOPS))
def test_stop_changes_nothing(name):
    src, want = pg.STOPS[name]; _, g, m, extra, _ = pg.directed()[name]; s, rows = pg.execute(src, g, m, extra, None); q = rows[-1]
    assert [x["status"] for x in rows[-3:]] == [want] * 3 and q["next_pc"] == q["pc"] and not (q["rd_we"] or q["mem_read"] or q["mem_write"]) and s.load(0x40, 4) == 0xCAFEF00D
def test_program_a(): s, rows = pg.execute(pg.A, {}, {}, 0, 20); assert [q["rd_data"] for q in rows] == [5, 7, 12, 7, 0] and s.pc == 20
def test_program_b(): s, rows = pg.execute(pg.B, {}, {}, 0, 36); assert s.x[3:7] == [0x44, 0x11, 0x1122, 0x11223344] and [s.b[0x40 + i] for i in range(4)] == [0x44, 0x33, 0x22, 0x11] and rows[-1]["mem_read"]
def test_program_c(): s, rows = pg.execute(pg.C, {6: 0x66}, {}, 0, 24); assert [q["pc"] for q in rows] == [0, 4, 8, 4, 8, 4, 8, 12, 20] and (s.x[5], s.x[6], s.x[7]) == (16, 0x66, 7)
def test_utility(): s, rows = pg.execute(pg.UTILITY, {10: 0x2000, 11: 0x2004}, {0x2000: 230}, 0, 0x100C); assert s.load(0x2004, 4) == 231 and s.x[5] == 231
def test_comparator():
    rows = [dict(zip(SCHEMA, row_text("p", i, q))) for i, q in enumerate(pg.execute(pg.C, {}, {}, 0, 24)[1])]; assert compare(rows, rows) is None; bad = [dict(q) for q in rows]; bad[5]["next_pc"] = "0"; bad[7]["rd_data"] = "0"; d = compare(rows, bad); assert (d["row"], d["field"]) == (5, "next_pc") and compare(rows, rows[:-1])["field"] == "row count"
def test_status_rules(): assert final_status("deferred", "legal", 0, 1, 0) == "supported" and final_status("deferred", "legal", 1, 0, 1) == "illegal" and final_status("deferred", None, 0, 0, 0) == "deferred"
def test_text_round_trip():
    r = random.Random(3)
    for _ in range(3000):
        n = r.choice(list(OPS)); t = OPS[n][0]; imm = {"R": 0, "SH": r.randrange(32), "I": r.randrange(-2048, 2048), "S": r.randrange(-2048, 2048), "B": 2 * r.randrange(-2048, 2048), "U": r.getrandbits(20), "J": 2 * r.randrange(-2**19, 2**19)}[t]; w = encode(n, r.randrange(32), r.randrange(32), r.randrange(32), imm); assert assemble([text(w)])[0] == w and decode(w)["name"] == n
def test_agrees_with_chapter_10_oracle():
    """Random words and random state, including illegal and misaligned cases. The Chapter 10 oracle was written separately."""
    code = ("import sys,random; sys.path[:0]=sys.argv[1:3]\nimport memory_model as mm, step_model as sm\nr=random.Random(11); n=0\n"
            "for k in range(6000):\n w=r.getrandbits(32)\n if r.random()<.9: w=w&~127|r.choice([0x33,0x13,0x37,0x17,0x6F,0x67,0x63,0x03,0x23,0x0F,0x73])\n if r.random()<.5: w&=~(0xBE<<24)\n a=[0]+[r.choice([r.getrandbits(32),4*r.randrange(900)]) for _ in range(31)]; W=[r.getrandbits(32) for _ in range(1024)]; pc=4*r.randrange(1<<20)\n"
            " c=mm.MemCore(W); c.pc=pc; [c.f.write(1,i,a[i]) for i in range(1,32)]; s=sm.State(pc,dict(enumerate(a)))\n q=c.step(w)\n"
            " if q.get('name') and (q['alu']>4092): continue\n s.b=dict(c.m.b) if not q.get('write') else {4*i+j:W[i]>>8*j&255 for i in range(1024) for j in range(4)}\n"
            " p=sm.step(s,w); st='supported deferred illegal access_misaligned'.split()[q['status'].index(1)]; st='target_misaligned' if st=='supported' and q.get('misaligned') else st\n"
            " assert (p['status'],s.pc)==(st,c.pc),(hex(w),p['status'],st,hex(s.pc),hex(c.pc)); assert all(s.x[i]==c.f.read(i) for i in range(32)),hex(w); assert all(s.load(4*i,4)==c.m.word(4*i) for i in range(0,1024,37)); n+=1\nprint(n)")
    R = Path(__file__).resolve().parents[2]; p = subprocess.run([sys.executable, "-c", code, str(R / "CH10/model"), str(R / "CH11/model")], capture_output=True, text=True); assert p.returncode == 0, p.stderr[-600:]; assert int(p.stdout) > 5000
