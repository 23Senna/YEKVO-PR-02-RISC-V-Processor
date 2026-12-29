#!/usr/bin/env python3
"""Annotated black-and-white waveform from a VCD.
Usage: wave.py FILE.vcd OUT.png sig1,sig2 "note" [time_ns_of_note] [t0:t1 in ns]"""
import re, sys, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Liberation Serif"
def read(f):
    s = open(f).read(); h, b = s.split("$enddefinitions", 1); n, u = re.search(r"\$timescale\s*(\d+)\s*(\w+)", h).groups()
    k = int(n) * {"s": 1e9, "ms": 1e6, "us": 1e3, "ns": 1, "ps": 1e-3, "fs": 1e-6}[u]; ids = {}; sc = []
    for l in h.splitlines():
        q = l.split()
        if not q: continue
        if q[0] == "$scope": sc.append(q[2])
        elif q[0] == "$upscope": sc.pop()
        elif q[0] == "$var": ids[".".join(sc + [q[4]])] = (q[3], int(q[2]))
    ch = {}; t = 0
    for l in b.splitlines():
        if not l or l[0] == "$": continue
        if l[0] == "#": t = int(l[1:]) * k
        elif l[0] in "bB": v, i = l[1:].split(); ch.setdefault(i, []).append((t, v))
        elif l[0] in "01xzXZ": ch.setdefault(l[1:], []).append((t, l[0]))
    return ids, ch, t
def hx(v, w): return "x" if re.search("[xzXZ]", v) else f"{int(v, 2):0{(w + 3) // 4}X}"
def plot(vcd, out, sigs, note, tn=None, win=None):
    ids, ch, end = read(vcd); t0, t1 = win or (0, end)
    if win is None and tn is not None:
        ts = sorted({t for e in ch.values() for t, _ in e}); gap = sorted(b - a for a, b in zip(ts, ts[1:]))[max(0, len(ts) // 2 - 1)] if len(ts) > 1 else 1
        if gap < 3 and end > 12 and "clk" not in sigs: t0, t1 = max(0, tn - 5), min(end, tn + 4)
        elif end > 160: t0, t1 = max(0, tn - 60), min(end, tn + 40)
    fig, ax = plt.subplots(figsize=(7.2, 0.36 * len(sigs) + 1.0)); y = len(sigs)
    for s in sigs:
        y -= 1; full = next((n for n in ids if n == s or n.endswith("." + s)), None)
        ax.text(t0 - (t1 - t0) * .01, y + .3, s, ha="right", va="center", fontsize=9)
        if not full: continue
        i, w = ids[full]; ev = ch.get(i, []); seg = [(max(a, t0), min(ev[j + 1][0] if j + 1 < len(ev) else t1, t1), v) for j, (a, v) in enumerate(ev)]
        prev = None
        for a, b, v in [g for g in seg if g[1] > g[0]]:
            if w == 1:
                lv = {"0": 0, "1": .62}.get(v, .31); ax.plot([a, b], [y + lv] * 2, "k-" if v in "01" else "k:", lw=1)
                if prev is not None and prev != lv: ax.plot([a, a], [y + prev, y + lv], "k-", lw=1)
                prev = lv
            else:
                ax.plot([a, b, b, a, a], [y, y, y + .62, y + .62, y], "k-", lw=.7); lab = hx(v, w)
                if (b - a) / (t1 - t0) > .011 * len(lab) + .004: ax.text((a + b) / 2, y + .29, lab, ha="center", va="center", fontsize=7.5)
    if tn is not None: ax.axvline(tn, color="k", ls="--", lw=.9)
    ax.set_xlim(t0, t1); ax.set_ylim(-.2, len(sigs)); ax.set_yticks([]); ax.set_xlabel("time (ns)", fontsize=9); ax.tick_params(labelsize=8)
    for q in ("top", "left", "right"): ax.spines[q].set_visible(False)
    ax.set_title("\n".join(textwrap.fill(l, 95) for l in note.split("\n")), fontsize=9, loc="left"); fig.savefig(out, dpi=170, bbox_inches="tight"); plt.close(fig)
if __name__ == "__main__":
    a = sys.argv; plot(a[1], a[2], a[3].split(","), a[4], float(a[5]) if len(a) > 5 and a[5] else None, tuple(map(float, a[6].split(":"))) if len(a) > 6 else None)
