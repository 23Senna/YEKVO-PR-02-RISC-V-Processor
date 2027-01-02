"""Schedule and boundary model of Chapter 17. It uses the schedule and authority rules of Chapter 16 and adds the data-memory request of MEM and the end of a program.
The core has no input that stops the fetch. After the last instruction it fetches the word 0. That word is illegal, so the program stops there; the test ends when this stop is reported."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH16/model"))
from programs16 import *
def request(row):
    """What the memory must see while this instruction is in MEM: (request, write, word address, byte enable, data)."""
    return (1, row["mem_write"], row["mem_addr"], row["mem_wstrb"], row["mem_wdata"]) if row["mem_read"] or row["mem_write"] else (0, 0, 0, 0, 0)
def make17(image, regs, mem, pc, rows):
    """(image, registers, memory, start, rows with the final stop, number of reported rows, final state)"""
    s = State(pc, regs, mem); _, r = run(image, len(rows), s, len(rows)); assert r == rows; end = s.copy() if hasattr(s, "copy") else s; words = end.words(); x = list(end.x); _, stop = run(image, 3, s, 3); assert all(q["status"] != "supported" for q in stop)
    return image, regs, mem, pc, rows + stop, len(rows) + 1, (x, words)
def simulate17(image, rows, count):
    """Cycles of authority.py until the last reported row is in WB."""
    w = simulate16(image, rows); n = next(i for i, c in enumerate(w) if c["stages"][4] == count - 1); return w[:n + 1]
def line17(c): a = line16(c).split(); return " ".join(a[:10] + a[11:])          # the store-to-load path of Chapter 15 is not needed: a store writes in MEM
