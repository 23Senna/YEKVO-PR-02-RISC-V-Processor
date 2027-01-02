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

# Code coverage of Chapters 15 to 18

Measured on 2 January 2027 with Verilator 5.054. Command: python3 common/scripts/coverage.py CH15 CH16 CH17 CH18

Only the new files of each chapter are listed.

| RTL file | Line | Toggle |
|---|---|---|
| CH15/rtl/edurv32_forward_select.sv | 7 of 7 | 74 of 74 |
| CH15/rtl/edurv32_hazard_compare.sv | 0 of 0 | 30 of 30 |
| CH15/rtl/edurv32_hazard_core.sv | 0 of 0 | 3520 of 4388 |
| CH15/rtl/edurv32_operand_mux.sv | 4 of 4 | 260 of 260 |
| CH15/rtl/edurv32_source_use.sv | 6 of 6 | 20 of 20 |
| CH15/rtl/edurv32_stall_control.sv | 0 of 0 | 52 of 52 |
| CH15/rtl/edurv32_store_forward.sv | 4 of 4 | 326 of 326 |
| CH16/rtl/edurv32_control_core.sv | 0 of 0 | 3604 of 4592 |
| CH16/rtl/edurv32_flow_next.sv | 7 of 7 | 268 of 282 |
| CH16/rtl/edurv32_kill_gen.sv | 0 of 0 | 10 of 10 |
| CH16/rtl/edurv32_redirect_qualify.sv | 0 of 0 | 254 of 266 |
| CH17/rtl/edurv32_core.sv | 0 of 0 | 3176 of 4198 |
| CH17/rtl/edurv32_core_commit.sv | 0 of 0 | 180 of 180 |
| CH17/rtl/edurv32_core_decode.sv | 0 of 0 | 610 of 710 |
| CH17/rtl/edurv32_core_execute.sv | 0 of 0 | 1134 of 1334 |
| CH17/rtl/edurv32_core_hazard.sv | 0 of 0 | 114 of 114 |
| CH17/rtl/edurv32_core_memory.sv | 0 of 0 | 942 of 1188 |
| CH17/rtl/edurv32_core_redirect.sv | 0 of 0 | 88 of 276 |
| CH18/rtl/edurv32_addr_decode.sv | 0 of 0 | 76 of 76 |
| CH18/rtl/edurv32_boot_rom.sv | 3 of 3 | 84 of 128 |
| CH18/rtl/edurv32_ram_be.sv | 11 of 11 | 158 of 158 |
| CH18/rtl/edurv32_reset_sync.sv | 4 of 4 | 10 of 10 |
| CH18/rtl/edurv32_soc.sv | 3 of 3 | 696 of 898 |
| CH18/rtl/edurv32_uart_tx.sv | 7 of 7 | 81 of 148 |

| Place | Meaning |
|---|---|
| Upper PC and target bits in the cores and the SoC | The test programs are short, so these bits stay 0. OPEN for large programs |
| uart_rdata, rdata_o bits 31 to 1 | Always 0, because STATUS has one bit |
| internal_illegal and similar signals | Always 0, because decode never sends a code that the blocks do not know |
| Default branches in blocks of Chapters 4 to 10 | The decoder of the complete core does not select them. They are tested in their own chapters |
