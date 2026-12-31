# CH08 interface tables

Selector codes (frozen from this chapter on):

| Control | Code | Source |
|---|---|---|
| alu_a_sel | 0, 1 | rs1 data, current PC |
| alu_a_sel | 2, 3 | Not supported: output 0 and illegal |
| alu_b_sel | 0, 1 | rs2 data, immediate. One bit, so there is no invalid code |
| wb_sel | 0, 1, 2 | ALU result, PC + 4, immediate |
| wb_sel | 3 | Not supported: output 0 and illegal |

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_alu_a_select | rs1_data_i, pc_i, sel_i | in | 32, 32, 2 | Sources and code |
| edurv32_alu_a_select | data_o, illegal_o | out | 32, 1 | Selected operand, unsupported code |
| edurv32_alu_b_select | rs2_data_i, imm_i, sel_i | in | 32, 32, 1 | Sources and code |
| edurv32_alu_b_select | data_o | out | 32 | Selected operand |
| edurv32_wb_select | alu_result_i, link_i, imm_i, sel_i | in | 32, 32, 32, 2 | Sources and code |
| edurv32_wb_select | data_o, illegal_o | out | 32, 1 | Value for rd, unsupported code |
| edurv32_datapath_select | rs1_data_i, rs2_data_i, pc_i, imm_i, alu_result_i, alu_a_sel_i, alu_b_sel_i, wb_sel_i | in | - | All sources and codes |
| edurv32_datapath_select | alu_a_o, alu_b_o, wb_data_o, illegal_o | out | 32, 32, 32, 1 | Three selected values, any unsupported code |
| edurv32_single_cycle_datapath | clk_i, pc_i, rs1_addr_i, rs2_addr_i, rd_addr_i, imm_i, alu_operation_i, selectors, rf_we_i | in | - | Explicit controls, no opcode |
| edurv32_single_cycle_datapath | rs1_data_o, rs2_data_o, alu_a_o, alu_b_o, alu_result_o, wb_data_o, four flags, illegal_o | out | - | Every value on the path |
| edurv32_controlled_slice | instruction_i, imm_kind_i, alu_operation_i, selectors, rf_we_i, is_branch_i, is_jal_i, is_jalr_i, commit_i | in | - | Instruction word plus explicit controls; Chapter 9 will generate them |
| edurv32_controlled_slice | pc_o and all intermediate values, rf_commit_o | out | - | rf_commit_o = 1 when rd is really written |
