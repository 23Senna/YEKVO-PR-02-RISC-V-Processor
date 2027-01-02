#!/usr/bin/env python3
"""MODEL18-001: the ledger has no overlap, every gap is reported, and the generated RTL package, assembler file and linker script use the same numbers."""
import csv, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "CH18/model"))
from address_oracle import *
bad = problems(MAP); G = gaps(MAP)
pkg = (R / "CH18/rtl/edurv32_soc_pkg.sv").read_text(); num = {n: int(v.replace("_", ""), 16) for n, v in re.findall(r"(\w+_BASE)\s*=\s*32'h([0-9A-Fa-f_]+)", pkg)}; bits = {n: int(v) for n, v in re.findall(r"(\w+)_BITS\s*=\s*(\d+)", pkg)}
for n, b, s in MAP:
    if num.get(f"{n}_BASE") != b or 1 << bits.get(n, 0) != s: bad.append(f"{n}: RTL package differs from the ledger")
ld = (R / "CH18/sw/link.ld").read_text()
if [int(x, 16) for x in re.findall(r"ORIGIN\s*=\s*0x([0-9A-Fa-f]+)", ld)] != [b for n, b, s in MAP if n != "UART"]: bad.append("linker script differs from the ledger")
if f"0x{[b for n, b, s in MAP if n == 'UART'][0]:08X}" not in (R / "CH18/sw/soc.inc").read_text().upper().replace("0X", "0x"): bad.append("soc.inc differs from the ledger")
for n, b, s in MAP: print(f"{n:5} {b:08X} to {b + s - 1:08X} {s:5} bytes")
for a, b in G: print(f"gap   {a:08X} to {b:08X}")
print("MISMATCH " + bad[0] if bad else f"{len(MAP)} regions, 0 overlaps, {len(G)} gaps, RTL = software = ledger"); sys.exit(bool(bad))
