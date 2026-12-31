# CH07 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_pc | clk_i, rst_ni | in | 1 | Rising edge; asynchronous active-low reset |
| edurv32_pc | next_pc_i | in | 32 | Next accepted instruction address |
| edurv32_pc | pc_o | out | 32 | Current instruction address, 0 after reset |
| edurv32_branch_compare | rs1_i, rs2_i, funct3_i | in | 32, 32, 3 | Operands and relation |
| edurv32_branch_compare | taken_o, illegal_o | out | 1 | Relation is true; funct3 is 010 or 011 |
| edurv32_control_decode | opcode_i | in | 7 | Major opcode |
| edurv32_control_decode | is_branch_o, is_jal_o, is_jalr_o | out | 1 | Control-flow class; all 0 for every other opcode |
| edurv32_control_flow | pc_i, rs1_i, rs2_i, imm_i, funct3_i | in | 32, 32, 32, 32, 3 | Address, operands, Chapter 6 immediate, function field |
| edurv32_control_flow | is_branch_i, is_jal_i, is_jalr_i | in | 1 | Class requests, at most one |
| edurv32_control_flow | next_pc_o, link_o | out | 32 | Selected candidate; always pc + 4 |
| edurv32_control_flow | branch_taken_o | out | 1 | Legal branch whose relation is true |
| edurv32_control_flow | redirect_o | out | 1 | Legal redirect |
| edurv32_control_flow | target_misaligned_o | out | 1 | Redirect target is not a multiple of 4 |
| edurv32_control_flow | illegal_o | out | 1 | Unsupported function field or more than one class |
| edurv32_cf_slice | commit_i | in | 1 | 1 lets the program counter accept the next address |
| edurv32_cf_slice | instruction_i, rf_we_i, rf_waddr_i, rf_wdata_i | in | 32, 1, 5, 32 | Word and temporary register preload port |
| edurv32_cf_slice | pc_o and all intermediate values | out | - | rd_o and link_o are information only; nothing is written back |
