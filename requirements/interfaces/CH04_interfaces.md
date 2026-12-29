# CH04 interface tables

## edurv32_alu (frozen, revision 1.0)

| Port | Direction | Width | Meaning |
|---|---|---|---|
| a_i, b_i | in | 32 | Operands |
| operation_i | in | 4 | Operation code |
| result_o | out | 32 | Result |
| zero_o | out | 1 | Result is 0 |
| negative_o | out | 1 | Bit 31 of the result |
| carry_o | out | 1 | ADD: carry out. SUB: 1 means no borrow. Other operations: 0 |
| overflow_o | out | 1 | Signed overflow of ADD or SUB. Other operations: 0 |
| illegal_o | out | 1 | Operation code A to F |

| Code | Operation | Result |
|---|---|---|
| 0 | ADD | a + b |
| 1 | SUB | a - b |
| 2 | AND | a AND b |
| 3 | OR | a OR b |
| 4 | XOR | a XOR b |
| 5 | SLL | a shifted left by b[4:0] |
| 6 | SRL | a shifted right by b[4:0], zero fill |
| 7 | SRA | a shifted right by b[4:0], sign fill |
| 8 | SLT | 1 when a < b, signed |
| 9 | SLTU | 1 when a < b, unsigned |
| A to F | Illegal | 0, illegal = 1 |

## Building blocks

| Module | Inputs | Outputs |
|---|---|---|
| edurv32_full_adder | a_i, b_i, carry_i | sum_o, carry_o |
| edurv32_ripple_adder | a_i, b_i (WIDTH), carry_i | sum_o (WIDTH), carry_o |
| edurv32_addsub | a_i, b_i (WIDTH), subtract_i | result_o (WIDTH), carry_o, overflow_o |
| edurv32_shift_compare | a_i, b_i (32), operation_i (codes 5 to 9) | result_o (32), 0 for other codes |
