#!/usr/bin/env python3
"""First-divergence comparator for two architectural traces. Usage: trace_compare.py REFERENCE.csv RTL.csv"""
import csv, sys
ORDER = ("pc", "instruction", "status", "next_pc", "rd_we", "rd", "rd_data", "mem_read", "mem_write", "mem_addr", "mem_wstrb", "mem_wdata")
def compare(ref, rtl):
    """None when equal, otherwise the first difference only. Row count is reported when one trace ends early."""
    for i, (a, b) in enumerate(zip(ref, rtl)):
        for f in ("program", "cycle", *ORDER):
            if str(a[f]) != str(b[f]): return dict(row=i, program=a["program"], cycle=a["cycle"], pc=a["pc"], instruction=a["instruction"], field=f, expected=a[f], actual=b[f])
    if len(ref) != len(rtl): return dict(row=min(len(ref), len(rtl)), program="", cycle="", pc="", instruction="", field="row count", expected=len(ref), actual=len(rtl))
def report(d):
    return "PASS: traces are equal" if d is None else "FIRST DIVERGENCE\n" + "\n".join(f"  {k:12}: {v}" for k, v in d.items())
if __name__ == "__main__":
    a, b = (list(csv.DictReader(open(p))) for p in sys.argv[1:3]); d = compare(a, b); print(f"{len(a)} reference rows, {len(b)} RTL rows"); print(report(d)); sys.exit(d is not None or not a)
