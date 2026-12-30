"""Chapter 0 reference model, written from the contract: y is 1 only when both inputs are 1.
It counts the inputs that are 1 and uses no AND operator, so it shares no expression with the RTL.
and_model.py   check the model against the hand table, then write evidence/CH00/vectors/and.txt"""
from pathlib import Path
HAND = {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 1}
def model(a, b): return int(a + b == 2)
if __name__ == "__main__":
    assert all(model(*k) == y for k, y in HAND.items()), "model differs from the hand table"
    out = Path(__file__).resolve().parents[2] / "evidence/CH00/vectors"; out.mkdir(parents=True, exist_ok=True)
    rows = [(a, b, model(a, b)) for a in (0, 1) for b in (0, 1)]
    (out / "and.txt").write_text("".join("%d %d %d\n" % r for r in rows)); print(f"model equals the hand table; {len(rows)} vectors, all input pairs")
