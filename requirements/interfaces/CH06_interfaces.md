# CH06 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_instruction_fields | instruction_i | in | 32 | Machine word |
| edurv32_instruction_fields | opcode_o, rd_o, funct3_o, rs1_o, rs2_o, funct7_o | out | 7, 5, 3, 5, 5, 7 | [6:0], [11:7], [14:12], [19:15], [24:20], [31:25] |
| edurv32_imm_gen | instruction_i, imm_kind_i | in | 32, 3 | Word and kind: 0 I, 1 S, 2 B, 3 U, 4 J |
| edurv32_imm_gen | imm_o | out | 32 | Immediate, 0 for kinds 5 to 7 |
| edurv32_imm_gen | illegal_kind_o | out | 1 | 1 for kinds 5 to 7 |
| edurv32_alu_decode | opcode_i, funct3_i, funct7_i | in | 7, 3, 7 | Instruction fields |
| edurv32_alu_decode | alu_operation_o | out | 4 | Frozen CH04 code, ADD when not valid |
| edurv32_alu_decode | operand_b_is_imm_o | out | 1 | Information for the CH08 operand mux |
| edurv32_alu_decode | valid_o | out | 1 | Legal OP or OP-IMM instruction |
| edurv32_alu_decode | illegal_o | out | 1 | OP or OP-IMM with an unsupported function |
| edurv32_decode_slice | clk_i, instruction_i, rf_we_i, rf_waddr_i, rf_wdata_i | in | 1, 32, 1, 5, 32 | Word and temporary preload port |
| edurv32_decode_slice | fields, decode outputs, rs1_data_o, rs2_data_o, result_o | out | - | rd_o is information only; nothing is written back |

The slice result is meaningful only when valid_o = 1 and operand_b_is_imm_o = 0.
