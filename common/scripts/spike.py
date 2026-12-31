"""GNU assembler and Spike (RISC-V ISA simulator) helpers. Both tools are independent of this project."""
import re, subprocess, tempfile
from collections import namedtuple
from pathlib import Path
P = "riscv64-unknown-elf-"; BASE = 0x80000000; Commit = namedtuple("Commit", "pc word rd value addr data")
def run(*c): return subprocess.run(c, check=True, capture_output=True, text=True).stdout
def build(asm, base):
    d = Path(tempfile.mkdtemp()); (d / "t.s").write_text(".option norelax\n.option norvc\n.globl _start\n_start:\n" + asm + "\n"); e = str(d / "t.elf")
    run(P + "as", "-march=rv32i", "-mabi=ilp32", "-o", str(d / "t.o"), str(d / "t.s")); run(P + "ld", "-N", "-m", "elf32lriscv", "--no-relax", f"-Ttext={base:#x}", "-o", e, str(d / "t.o")); return d, e
def assemble(lines):
    """Machine words of the given instructions, placed at address 0."""
    d, e = build("\n".join(lines) + "\n.balign 4\n.space 256", 0); run(P + "objcopy", "-O", "binary", "-j", ".text", e, str(d / "t.bin")); b = (d / "t.bin").read_bytes()
    return [int.from_bytes(b[i:i + 4], "little") for i in range(0, 4 * len(lines), 4)]
def check_words(pairs):
    got = assemble([a for a, _ in pairs]); print("instruction         predicted  assembler"); [print(f"{a:19} {w:08X}   {g:08X}  {'PASS' if w == g else 'MISMATCH'}") for (a, w), g in zip(pairs, got)]
    return sum(w != g for (_, w), g in zip(pairs, got))
def spike(asm, count):
    """Run at 0x80000000. Returns the commits in program order, the trap lines and the disassembly."""
    d, e = build(asm, BASE)
    subprocess.run(["spike", "--isa=rv32i", "--priv=m", f"-m{BASE:#x}:0x100000", "-l", "--log-commits", f"--log={d / 'log'}", f"--instructions={count}", e], capture_output=True, timeout=90); log = (d / "log").read_text()
    h = lambda x: int(x, 16) if x else None; C = []
    for p, w, x, v, a, m in re.findall(r"^core +0: 3 0x(\w+) \(0x(\w+)\)(?: x(\d+) +0x(\w+))?(?: mem 0x(\w+))?(?: 0x(\w+))?", log, re.M):
        if h(p) >= BASE: C.append(Commit(h(p), h(w), int(x) if x else None, h(v), h(a), h(m)))
    return C, [l.strip() for l in log.splitlines() if "exception" in l or "epc" in l or "tval" in l], [l for l in run(P + "objdump", "-d", "-M", "no-aliases,numeric", e).splitlines() if ":\t" in l]
