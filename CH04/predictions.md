# CH04 predictions (written and committed before any CH04 run)

| Question | Prediction |
|---|---|
| FFFFFFFF + 1 | Result 0, carry 1, overflow 0 |
| 7FFFFFFF + 1 | Result 80000000, carry 0, overflow 1 |
| 80000000 - 1 | Result 7FFFFFFF, carry 1 (no borrow), overflow 1 |
| 0 - 1 | Result FFFFFFFF, carry 0 (borrow), overflow 0 |
| SLT and SLTU of FFFFFFFF, 1 | 1 and 0 |
| Shift amount of b = 12345621 | 1 |
| Trace: 5+7, -2, XOR FFFFFFFF, SLTU 16 | 12, 10, FFFFFFF5, 0 |
| 4-bit adder with the carry from bit 1 to bit 2 cut | 96 of 256 pairs wrong, first at a=1, b=3 |
| Forgotten +1 in SUB | Every difference is one too small |
