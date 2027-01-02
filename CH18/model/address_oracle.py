"""Address-ownership oracle (MODEL18-001). It reads the ledger CH18/config/memory_map.csv and compares intervals. It does not know how the RTL decodes."""
import csv
from pathlib import Path
LEDGER = Path(__file__).resolve().parents[1] / "config/memory_map.csv"
def regions(path=LEDGER): return [(q["region"], int(q["base"], 16), int(q["size"], 16)) for q in csv.DictReader(open(path))]
def problems(R):
    """Overlaps, empty or too large regions, and bases that are not multiples of 4."""
    bad = [f"{n}: size {s}" for n, b, s in R if s <= 0 or b + s > 1 << 32] + [f"{n}: base not a word address" for n, b, s in R if b % 4 or s % 4]; L = sorted(R, key=lambda q: q[1])
    return bad + [f"{a[0]} overlaps {c[0]} at {c[1]:08X}" for i, a in enumerate(L) for c in L[i + 1:] if a[1] + a[2] > c[1]]
def gaps(R):
    """Address ranges without an owner: (first, last)."""
    out = []; at = 0
    for n, b, s in sorted(R, key=lambda q: q[1]):
        if b > at: out.append((at, b - 1))
        at = max(at, b + s)
    return out + ([(at, (1 << 32) - 1)] if at < 1 << 32 else [])
MAP = regions()
def region(a, R=MAP): L = [n for n, b, s in R if b <= a < b + s]; assert len(L) < 2, f"{a:08X} has {L}"; return L[0] if L else None
def data_owner(a): r = region(a); return r if r in ("RAM", "UART") else None          # a data access to the boot ROM has no owner (access policy in the ledger)
