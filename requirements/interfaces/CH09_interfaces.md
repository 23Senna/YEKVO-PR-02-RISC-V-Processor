# CH09 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_control_unit | opcode_i, funct3_i | in | 7, 3 | Chapter 6 fields |
| edurv32_control_unit | alu_dec_operation_i, alu_dec_valid_i, alu_dec_illegal_i | in | 4, 1, 1 | Chapter 6 arithmetic decoder outputs |
| edurv32_control_unit | imm_kind_o | out | 3 | Chapter 6 immediate code |
| edurv32_control_unit | alu_operation_o | out | 4 | Chapter 4 ALU code |
| edurv32_control_unit | alu_a_sel_o, alu_b_sel_o, wb_sel_o | out | 2, 1, 2 | Chapter 8 selector codes |
| edurv32_control_unit | rf_we_o | out | 1 | The instruction is allowed to write rd |
| edurv32_control_unit | is_branch_o, is_jal_o, is_jalr_o | out | 1 | Chapter 7 class requests |
| edurv32_control_unit | supported_o, deferred_o, illegal_o | out | 1 | Exactly one is 1 |
| edurv32_nonmem_core | clk_i, rst_ni, run_i, instruction_i | in | 1, 1, 1, 32 | run_i = 1 lets the instruction commit |
| edurv32_nonmem_core | control word and status | out | - | Outputs of the control unit |
| edurv32_nonmem_core | pc_o, imm_o, operands, ALU result, wb_data_o, next_pc_o, link_o, branch_taken_o, target_misaligned_o, rf_commit_o | out | - | Outputs of the Chapter 8 slice |

## Control table

| Class | imm_kind | ALU-A | ALU-B | ALU | Write-back | rf_we | Flow | Status |
|---|---|---|---|---|---|---|---|---|
| OP | 0 (unused) | 0 | 0 | Decoder | 0 | 1 | Next | Supported |
| OP-IMM | 0 (I) | 0 | 1 | Decoder | 0 | 1 | Next | Supported |
| LUI | 3 (U) | 0 | 0 | ADD | 2 | 1 | Next | Supported |
| AUIPC | 3 (U) | 1 | 1 | ADD | 0 | 1 | Next | Supported |
| JAL | 4 (J) | 0 | 0 | ADD | 1 | 1 | JAL | Supported |
| JALR | 0 (I) | 0 | 0 | ADD | 1 | 1 | JALR | Supported |
| BRANCH | 2 (B) | 0 | 0 | ADD | 0 | 0 | Branch | Supported |
| LOAD | 0 (I) | 0 | 0 | ADD | 0 | 0 | Stop | Deferred |
| STORE | 1 (S) | 0 | 0 | ADD | 0 | 0 | Stop | Deferred |
| MISC-MEM, SYSTEM | 0 | 0 | 0 | ADD | 0 | 0 | Stop | Deferred |
| Anything else | 0 | 0 | 0 | ADD | 0 | 0 | Stop | Illegal |
