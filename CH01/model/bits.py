"""Chapter 1 reference model, written from the representation contract (no RTL involved)."""
import random
SEED = 20261229
def mask(width):
    if width <= 0: raise ValueError("width must be positive")
    return (1 << width) - 1
def to_bits(value, width): return format(value & mask(width), f"0{width}b")
def as_unsigned(value, width): return value & mask(width)
def as_signed(pattern, width):
    # weight view: the top bit weighs -2^(N-1), every other bit +2^i
    b = to_bits(pattern, width)
    return -int(b[0]) * 2 ** (width - 1) + sum(int(c) * 2 ** (width - 2 - i) for i, c in enumerate(b[1:]))
def field(word, hi, lo): return (word >> lo) & mask(hi - lo + 1)
def rebuild(parts):
    """parts: list of (value, hi, lo) that together cover bits 31..0 exactly once."""
    seen, w = 0, 0
    for v, hi, lo in parts:
        m = mask(hi - lo + 1) << lo
        if seen & m: raise ValueError("fields overlap")
        seen |= m; w |= v << lo
    if seen != mask(32): raise ValueError("fields do not cover the word")
    return w
def truth_table(fn, names):
    n = fn.__code__.co_argcount
    if n != len(names): raise ValueError(f"function takes {n} inputs, {len(names)} declared")
    return [(*[(i >> (n - 1 - k)) & 1 for k in range(n)], fn(*[(i >> (n - 1 - k)) & 1 for k in range(n)]) & 1) for i in range(1 << n)]
def inspect(word_hex, slices=((31, 25), (24, 20), (19, 15), (14, 12), (11, 7), (6, 0))):
    """Bitfield Inspector: normalized hex, binary, unsigned, signed, slices, rebuilt word."""
    w = int(word_hex, 16)
    if not 0 <= w <= mask(32): raise ValueError("not a 32-bit word")
    f = {f"[{h}:{l}]": field(w, h, l) for h, l in slices}
    return dict(hex=f"0x{w:08X}", binary=to_bits(w, 32), unsigned=w, signed=as_signed(w, 32), fields=f,
                rebuilt=f"0x{rebuild([(field(w, h, l), h, l) for h, l in slices]):08X}")
