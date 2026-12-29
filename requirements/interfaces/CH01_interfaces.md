# CH01 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_logic_unit | a_i, b_i | in | 1 | Operands |
| edurv32_logic_unit | and_o, or_o, xor_o, not_a_o, nand_o, nor_o, xnor_o | out | 1 | One output per gate |
| edurv32_mask_unit | a_i, b_i | in | 32 | Operands (bit patterns, no sign) |
| edurv32_mask_unit | op_i | in | 2 | 00 AND, 01 OR, 10 XOR, 11 NOT a |
| edurv32_mask_unit | result_o | out | 32 | Result |
| edurv32_bit_mask | word_i, mask_i | in | WIDTH (32) | Word and selection mask |
| edurv32_bit_mask | masked_o | out | WIDTH | word_i AND mask_i |
| edurv32_bit_mask | nonzero_o | out | 1 | 1 when any selected bit is 1 |

All modules are combinational: no clock, no reset, no stored state, outputs valid after propagation delay.
