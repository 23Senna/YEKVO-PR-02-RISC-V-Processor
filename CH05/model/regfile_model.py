"""Chapter 5 architectural register-state model. None = never written (unknown)."""
SEED = 20261229
class RegFile:
    def __init__(self): self.x = {}                      # only registers that software has written
    def read(self, a):
        if not 0 <= a < 32: raise ValueError("address")
        return 0 if a == 0 else self.x.get(a)
    def read_pair(self, a, b): return self.read(a), self.read(b)
    def write(self, we, a, d):
        if not 0 <= a < 32 or not 0 <= d < 2 ** 32: raise ValueError("range")
        if we and a: self.x[a] = d
