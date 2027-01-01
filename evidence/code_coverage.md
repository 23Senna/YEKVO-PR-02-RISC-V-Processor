# Code coverage of Chapters 1 to 4

Measured on 1 January 2027 with Verilator 5.054. The RTL and the tests of Day 1 were not changed.
Command: python3 common/scripts/coverage.py CH01 CH02 CH03 CH04

Line: each branch was executed. Toggle: each bit went from 0 to 1 and from 1 to 0. A block without a branch has no line points.

| RTL file | Line | Toggle |
|---|---|---|
| CH01/rtl/ch01_width_review.sv | 0 of 0 | 107 of 134 |
| CH01/rtl/edurv32_bit_mask.sv | 0 of 0 | 194 of 194 |
| CH01/rtl/edurv32_logic_unit.sv | 1 of 1 | 15 of 18 |
| CH01/rtl/edurv32_mask_unit.sv | 5 of 5 | 195 of 196 |
| CH02/rtl/edurv32_compare.sv | 0 of 0 | 134 of 134 |
| CH02/rtl/edurv32_decoder.sv | 3 of 3 | 76 of 76 |
| CH02/rtl/edurv32_field_router.sv | 0 of 0 | 110 of 110 |
| CH02/rtl/edurv32_mux.sv | 4 of 4 | 326 of 326 |
| CH02/rtl/edurv32_priority8.sv | 10 of 10 | 21 of 24 |
| CH03/rtl/edurv32_counter.sv | 4 of 4 | 22 of 22 |
| CH03/rtl/edurv32_dff.sv | 1 of 1 | 6 of 6 |
| CH03/rtl/edurv32_fsm3.sv | 14 of 14 | 26 of 26 |
| CH03/rtl/edurv32_register.sv | 4 of 4 | 134 of 134 |
| CH03/rtl/edurv32_sequencer.sv | 15 of 15 | 32 of 34 |
| CH03/rtl/edurv32_sync2.sv | 3 of 3 | 10 of 10 |
| CH03/rtl/edurv32_updown_counter.sv | 4 of 4 | 16 of 16 |
| CH04/rtl/edurv32_addsub.sv | 0 of 0 | 262 of 262 |
| CH04/rtl/edurv32_alu.sv | 12 of 12 | 344 of 346 |
| CH04/rtl/edurv32_full_adder.sv | 0 of 0 | 10 of 10 |
| CH04/rtl/edurv32_ripple_adder.sv | 0 of 0 | 68 of 70 |
| CH04/rtl/edurv32_shift_compare.sv | 6 of 7 | 199 of 200 |

## What was not reached

| Place | Meaning |
|---|---|
| CH04/rtl/edurv32_shift_compare.sv, line 14 | The default branch (result 0 for any other operation code) was not tested in this block. OPEN |
| CH03/rtl/edurv32_sequencer.sv, state_d[2] | Always 0, because the states are 0 to 3 |
| All other toggle points | The bit went to 1 but did not go back to 0 in the test |

The exact points are in evidence/CH0x/code_coverage.csv. Chapters 5 to 11, 13 and 14 have functional coverage tables in their own evidence folders.
