module edurv32_fields_sva (input logic [31:0] instruction_i, input logic [6:0] opcode_o, funct7_o, input logic [4:0] rd_o, rs1_o, rs2_o, input logic [2:0] funct3_o);
  always_comb begin
    a_opcode: assert final (opcode_o == instruction_i[6:0]);
    a_rd:     assert final (rd_o == instruction_i[11:7]);
    a_funct3: assert final (funct3_o == instruction_i[14:12]);
    a_rs1:    assert final (rs1_o == instruction_i[19:15]);
    a_rs2:    assert final (rs2_o == instruction_i[24:20]);
    a_funct7: assert final (funct7_o == instruction_i[31:25]);
  end
endmodule
bind edurv32_instruction_fields edurv32_fields_sva u_sva (.*);
