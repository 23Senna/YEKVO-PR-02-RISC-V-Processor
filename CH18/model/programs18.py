"""Programs of Chapter 18: (image, registers, RAM, clock cycles per UART bit). Results come from soc_model.run_soc."""
from soc_model import *
from programs17 import DIRECTED, CHAIN, MIX, suites17
RAM, UART = BASE["RAM"], BASE["UART"]; UP = (9, 10, 27, 28)
def rebase(regs): return {i: u32(v + RAM) if i in UP and v < SIZE_["RAM"] else v for i, v in regs.items()}
R18 = {**rebase(R16), 26: UART, 25: RAM}; M18 = {a + RAM: w for a, w in MEM0.items()}
HEX = Path(__file__).resolve().parents[1] / "sw/boot.hex"
def boot_image(): return {4 * i: int(w, 16) for i, w in enumerate(HEX.read_text().split())}
MESSAGE = b"EduRV-32 OK\n"
def P(src, regs=R18, mem=M18, div=4): return assemble(src) if isinstance(src, str) else src, regs, mem, div
ONE_CHAR = "addi x5,x0,0x55\nsb x5,0(x26)\nlw x6,0(x10)\nlw x7,4(x26)"                                      # FAIL18-001: one byte to the UART, then RAM and STATUS
WAIT = "lw x5,4(x26)\nandi x5,x5,1\nbne x5,x0,.-8"
MEM = {"sb_0": "sb x12,0(x10)\nlw x6,0(x10)", "sb_1": "sb x12,1(x10)\nlw x6,0(x10)", "sb_2": "sb x12,2(x10)\nlw x6,0(x10)", "sb_3": "sb x12,3(x10)\nlw x6,0(x10)", "sh_0": "sh x12,0(x10)\nlw x6,0(x10)", "sh_2": "sh x12,2(x10)\nlw x6,0(x10)", "sw": "sw x12,0(x10)\nlw x6,0(x10)",
    "neighbours": "sb x12,3(x10)\nsb x14,4(x10)\nsh x11,-2(x10)\nlw x6,-4(x10)\nlw x7,0(x10)\nlw x8,4(x10)", "all_loads": "sw x11,0(x10)\nlb x1,3(x10)\nlbu x2,3(x10)\nlh x3,2(x10)\nlhu x4,2(x10)\nlb x5,0(x10)\nlw x6,0(x10)", "first_last": "sw x11,0(x25)\nsw x12,0x3fc(x25)\nlw x6,0(x25)\nlw x7,0x3fc(x25)"}
def uart_programs():
    T = {f"byte_{b:02X}": P(f"addi x6,x0,{b}\nsb x6,0(x26)\n" + WAIT) for b in (0, 0xFF, 0x55, 0xAA, 0x01, 0x80)}
    T["two_bytes"] = P(f"addi x6,x0,0x41\nsb x6,0(x26)\n{WAIT}\naddi x6,x0,0x42\nsb x6,0(x26)\n{WAIT}"); T["write_while_busy"] = P(f"addi x6,x0,0x41\naddi x7,x0,0x42\nsb x6,0(x26)\nsb x7,0(x26)\nlbu x8,4(x26)\n{WAIT}\nlw x9,4(x26)")
    T["word_and_half"] = P(f"sw x12,0(x26)\n{WAIT}\nsh x13,0(x26)\n{WAIT}"); T["other_lanes"] = P("sb x12,1(x26)\nsb x12,2(x26)\nsb x12,3(x26)\nsh x12,2(x26)\nlw x6,4(x26)\nlw x7,0(x26)"); T["status_is_read_only"] = P("sw x11,4(x26)\nsw x11,8(x26)\nsw x11,12(x26)\nlw x6,4(x26)\nlw x7,8(x26)\nlw x8,12(x26)")
    T["status_bytes"] = P("addi x6,x0,0x41\nsb x6,0(x26)\nlbu x7,4(x26)\nlbu x8,5(x26)\nlhu x9,4(x26)\nlhu x1,6(x26)\nlb x2,4(x26)"); return T
M_MAP = {**M18, **{RAM + i: 0xC0DE0000 + i for i in (0, 4, 8, 12, 16, 0x3F8, 0x3FC)}}             # RAM words that share the low address bits with the tested addresses
def map_programs():
    """First, last and neighbour words of every region, a far alias of each region, and the boot ROM as data."""
    A = {}
    for n, b, s in MAP: A.update({f"{n}_first": b, f"{n}_last": b + s - 4, f"{n}_after": b + s, **({f"{n}_before": b - 4} if b else {}), f"{n}_bit_31": b ^ 1 << 31, f"{n}_bit_29": b ^ 1 << 29 if n != "RAM" else b ^ 1 << 30})
    A["top"] = 0xFFFFFFFC; T = {n: P("sw x11,0(x24)\nlw x6,0(x24)\nsb x12,2(x24)\nlhu x7,2(x24)\nlw x8,0(x25)\nlw x9,0x3fc(x25)\nlw x1,0x80(x25)", {**R18, 24: a}, M_MAP) for n, a in A.items()}
    T["fetch_after_rom"] = P("addi x5,x0,0x400\njalr x1,0(x5)\naddi x6,x0,1"); T["fetch_from_ram"] = P("sw x12,0(x25)\njalr x1,0(x25)\naddi x6,x0,1"); T["fetch_last_word"] = P(assemble("addi x5,x0,0x3fc\njalr x1,0(x5)\n.org 0x3fc\naddi x6,x0,7")); return T
def suites18():
    O = suites17(); fit = lambda e: max(e[0]) < SIZE_["ROM"] and e[3] == 0 and e[5] < 250; re = lambda e: P(e[0], rebase({**R18, **e[1]} if len(e[1]) > 5 else e[1]), {a + RAM: w for a, w in e[2].items() if a < SIZE_["RAM"]})
    S = {"char": {"one_char": P(ONE_CHAR)}, "boot": {"boot": P(boot_image(), {}, {})}, "boot_real": {"boot_real": P(boot_image(), {}, {}, 217)}, "mem": {n: P(s) for n, s in MEM.items()}, "uart": uart_programs(), "map": map_programs()}
    S["core"] = {f"{k}_{n}": re(e) for k in ("golden", "directed", "chain", "isa", "owners", "boundary", "old_store", "cases") for n, e in O[k].items() if fit(e)}; S["random"] = {n: re(e) for k in ("mixed", "flow", "bulk", "dense") for n, e in list(O[k].items())[:60] if fit(e)}
    S["campaign"] = {"one_char": S["char"]["one_char"], **{n: S["map"][n] for n in ("RAM_after", "RAM_bit_31", "UART_last")}, "sb_1": S["mem"]["sb_1"], "two_bytes": S["uart"]["two_bytes"], "other_lanes": S["uart"]["other_lanes"]}; return S
