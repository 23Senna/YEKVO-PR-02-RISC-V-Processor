#!/usr/bin/env python3
"""Builds boot.s with the GNU tools and the generated linker script. Writes boot.hex and evidence/CH18/boot_disassembly.txt. --check: boot.hex must already be equal."""
import hashlib, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "common/scripts")); import spike as sp
sw = R / "CH18/sw"; go = lambda *a: subprocess.run([sp.P + a[0], *map(str, a[1:])], check=True, capture_output=True, text=True).stdout
with tempfile.TemporaryDirectory() as d:
    d = Path(d); go("as", "-march=rv32i", "-mabi=ilp32", "-I", sw, "-o", d / "a.o", sw / "boot.s"); go("ld", "-m", "elf32lriscv", "-T", sw / "link.ld", "-e", "_start", "-o", d / "a", d / "a.o"); go("objcopy", "-O", "binary", d / "a", d / "b"); b = (d / "b").read_bytes(); dis = go("objdump", "-d", "-M", "no-aliases,numeric", d / "a")
hx = "".join(f"{int.from_bytes(b[i:i + 4], 'little'):08x}\n" for i in range(0, len(b), 4)); p = sw / "boot.hex"; same = p.exists() and p.read_text() == hx; check = "--check" in sys.argv
if not check: p.write_text(hx, newline="\n")
H = [f"boot.s    sha256 {hashlib.sha256((sw / 'boot.s').read_bytes()).hexdigest()}", f"boot.hex  sha256 {hashlib.sha256(hx.encode()).hexdigest()}"]; ev = R / "evidence/CH18"; ev.mkdir(parents=True, exist_ok=True); (ev / "boot_disassembly.txt").write_text("\n".join(l for l in dis.splitlines() if ":" in l and "file format" not in l and "Disassembly" not in l) + "\n\n" + "\n".join(H) + "\n", newline="\n")
print(f"boot program: {len(b) // 4} words of {1024 // 4}", *H, sep="\n"); print("boot.hex equal to the new build" if same else "boot.hex written" if not check else "boot.hex DIFFERENT"); sys.exit(check and not same)
