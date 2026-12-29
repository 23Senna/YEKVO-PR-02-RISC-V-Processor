"""Chapter 2 reference model: plain Python, from the interface tables."""
SEED = 20261229
def mux(sources, sel):
    return (sources[sel], 0) if 0 <= sel < len(sources) else (0, 1)      # (value, illegal)
def decoder(index, enable, n=5):
    return [int(enable and k == index) for k in range(2 ** n)]            # list, element k = output k
def onehot_word(index, enable, n=5): return sum(b * 2 ** k for k, b in enumerate(decoder(index, enable, n)))
def signed32(x): return x - 2 ** 32 if x >= 2 ** 31 else x
def compare(a, b): return int(a == b), int(a < b), int(signed32(a) < signed32(b))
def bits(word, hi, lo): return int(format(word, "032b")[31 - hi:32 - lo], 2)   # text slice, not shift and mask
def route(word, sel):
    f, ill = mux([bits(word, 19, 15), bits(word, 24, 20), bits(word, 11, 7)], sel)
    return f, onehot_word(f, not ill), ill
def equivalent(f, g, n):
    for i in range(2 ** n):
        v = [(i >> (n - 1 - k)) & 1 for k in range(n)]
        if bool(f(*v)) != bool(g(*v)): return v
    return None
def critical_path(delay, edges):
    """delay: node -> delay; edges: node -> list of fan-in nodes. Longest path by memoised recursion."""
    memo = {}
    def best(n):
        if n not in memo:
            memo[n] = None                                               # marks 'in progress' to catch loops
            c = [best(p) for p in edges.get(n, [])]
            if None in c: raise ValueError("combinational cycle")
            d, path = max(c, default=(0, []), key=lambda x: x[0]); memo[n] = (d + delay[n], path + [n])
        return memo[n]
    return max((best(n) for n in delay), key=lambda x: x[0])
