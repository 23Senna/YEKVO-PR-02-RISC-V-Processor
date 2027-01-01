"""Cycle-schedule model: where is each instruction in each clock cycle? It knows no values and no instruction meaning."""
STAGES = ("IF", "ID", "EX", "MEM", "WB")
def advance(slots, incoming=None): return [incoming, *slots[:4]]
def occupancy(fetch):
    """fetch: one token or None for each cycle. Returns one row [IF, ID, EX, MEM, WB] per cycle until the pipeline is empty."""
    rows = []; s = [None] * 5
    for t in [*fetch, None, None, None, None]: s = advance(s, t); rows.append(s)
    return rows
def fetch_list(slots):
    """slots[i] = cycle in which instruction i is fetched."""
    f = [None] * (slots[-1] + 1)
    for i, c in enumerate(slots): f[c] = i
    return f
def commit_cycles(rows): return [(i, r[4]) for i, r in enumerate(rows) if r[4] is not None]
def table(rows, name=lambda t: f"I{t}"): return [[str(i + 1), *("-" if t is None else name(t) for t in r)] for i, r in enumerate(rows)]
