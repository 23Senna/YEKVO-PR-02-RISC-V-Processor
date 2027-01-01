"""Read the first-divergence line that the testbench prints and name the responsible domain."""
import re
LINE = re.compile(r"MISMATCH t=(\d+) program=(\S+) instr=(-?\d+) cycle=(-?\d+) phase=(\S) field=(\S+) expected=(\w+) actual=(\w+)")
def parse(line):
    m = LINE.search(line); return None if m is None else dict(zip(("time", "program", "instr", "cycle", "phase", "field", "expected", "actual"), m.groups()))
def domain(field):
    if field == "phase": return "sequencing"
    if field in ("valid", "instr", "instr_pc", "a", "b", "imm", "exec", "cond", "mdr"): return "temporary state"
    return "architectural effect"
