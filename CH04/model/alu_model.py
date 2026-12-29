"""Chapter 4 ALU oracle based on mathematical integers, not on the RTL structure."""
SEED = 20261229
OPS = ("ADD", "SUB", "AND", "OR", "XOR", "SLL", "SRL", "SRA", "SLT", "SLTU")
MANDATORY = [0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFE, 0xFFFFFFFF, 0xAAAAAAAA, 0x55555555]
def signed(x, w=32): return x - 2 ** w if x >= 2 ** (w - 1) else x
def addsub(a, b, sub, w=32):
    """(result, carry, overflow). SUB carry = 1 means no borrow."""
    m = a - b if sub else a + b; s = signed(a, w) - signed(b, w) if sub else signed(a, w) + signed(b, w)
    return m % 2 ** w, int(a >= b) if sub else int(m >= 2 ** w), int(not -2 ** (w - 1) <= s < 2 ** (w - 1))
def bitwise(a, b, table): return sum(table[(a // 2 ** i) % 2 * 2 + (b // 2 ** i) % 2] * 2 ** i for i in range(32))
def alu(op, a, b):
    c = v = ill = 0; n = b % 32
    if op in (0, 1): r, c, v = addsub(a, b, op)
    elif op == 2: r = bitwise(a, b, (0, 0, 0, 1))
    elif op == 3: r = bitwise(a, b, (0, 1, 1, 1))
    elif op == 4: r = bitwise(a, b, (0, 1, 1, 0))
    elif op == 5: r = a * 2 ** n % 2 ** 32
    elif op == 6: r = a // 2 ** n
    elif op == 7: r = signed(a) // 2 ** n % 2 ** 32          # floor division keeps the sign
    elif op == 8: r = int(signed(a) < signed(b))
    elif op == 9: r = int(a < b)
    else: r, ill = 0, 1
    return dict(result=r, zero=int(r == 0), negative=int(r >= 2 ** 31), carry=c, overflow=v, illegal=ill)
def ripple(a, b, w=4, cut=None):
    """Bit-by-bit adder. cut = i removes the carry into bit i."""
    c, s = 0, 0
    for i in range(w):
        if i == cut: c = 0
        t = (a >> i) % 2 + (b >> i) % 2 + c; s += t % 2 * 2 ** i; c = t // 2
    return s, c
