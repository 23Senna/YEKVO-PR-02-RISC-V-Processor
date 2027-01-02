"""Predicted first difference of the SoC defects, written before the first RTL run. A wrong decoder is described by a wrong owner for an address; the rest follows from soc_model."""
import csv
from programs18 import *
inside = lambda a, n, k=1: BASE[n] <= a < BASE[n] + k * SIZE_[n]; right = lambda a: (int(inside(a, "RAM")), int(inside(a, "UART")), int(not inside(a, "RAM") and not inside(a, "UART")))
DECODE = {"UART address selects the RAM": lambda a: (int(inside(a, "RAM") or inside(a, "UART")), 0, right(a)[2]), "UART range moved to 30000000": lambda a: (right(a)[0], int(0x30000000 <= a < 0x30000010), int(not right(a)[0] and not 0x30000000 <= a < 0x30000010)), "UART address selects RAM and UART": lambda a: (int(right(a)[0] or right(a)[1]), *right(a)[1:]),
    "RAM range twice as large": lambda a: (int(inside(a, "RAM", 2)), right(a)[1], int(not inside(a, "RAM", 2) and not right(a)[1])), "Address bit 31 not decoded": lambda a: right(a & 0x7FFFFFFF)}
C = suites18()["campaign"]; R = {n: run_soc(*e) for n, e in C.items()}; out = []
def first(test):
    for n, (rows, u, s) in R.items():
        for q in rows:
            if (q["mem_read"] or q["mem_write"]) and (f := test(q, u)): return (f[0], n, q["cycle"], *f[1:])
for name, wrong in DECODE.items(): out.append((name, *first(lambda q, u: next((("ownership", f, e, a) for f, e, a in zip(("sel_ram", "sel_uart", "unmapped"), right(q["owner"][1]), wrong(q["owner"][1])) if e != a), None))))
acc = lambda q, u: any(c == q["cycle"] for c, _ in u.frames); byte = lambda q, u: next(b for c, b in u.frames if c == q["cycle"])
ram0 = C["sb_1"][2][RAM + 0x80]; q1 = R["sb_1"][0][0]; merged = ram0 & ~0xFF00 | q1["mem_wdata"] & 0xFF00; out.append(("RAM writes the whole word", "target", "sb_1", q1["cycle"], "ram_word", f"{merged:x}", f"{q1['mem_wdata']:x}"))
out.append(("UART takes byte 1 of the word", *first(lambda q, u: ("target", "uart_byte", f"{byte(q, u):x}", f"{q['mem_wdata'] >> 8 & 255:x}") if acc(q, u) else None)))
out.append(("UART ignores the byte enable", *first(lambda q, u: ("target", "uart_accept", 0, 1) if q["mem_write"] and q["owner"][0] == "UART" and q["owner"][1] & 12 == 0 and q["owner"][1] % 4 and not acc(q, u) else None)))
out.append(("UART sends bit 7 first", "external", "one_char", R["one_char"][1].frames[0][0] + 1 + 4, "tx", 1, 0))                     # 55: bit 0 is 1, bit 7 is 0
out.append(("Instruction address shifted by one word", "fetch", "one_char", 1, "instruction", "5500293", "5d0023"))
if __name__ == "__main__":
    with open(Path(__file__).resolve().parents[1] / "expected/mutations.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["no", "defect", "first_checker", "program", "cycle", "field", "expected", "actual"]); c.writerows((i, *o) for i, o in enumerate(out, 1))
    for o in out: print(*o, sep=" | ")
