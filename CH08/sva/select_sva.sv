module edurv32_alu_a_select_sva (input logic [31:0] rs1_data_i, pc_i, data_o, input logic [1:0] sel_i, input logic illegal_o);
  always_comb begin
    a_a_rs1: assert final (sel_i != 2'd0 || (data_o == rs1_data_i && !illegal_o));
    a_a_pc:  assert final (sel_i != 2'd1 || (data_o == pc_i && !illegal_o));
    a_a_bad: assert final (sel_i < 2'd2 || (data_o == 32'b0 && illegal_o));
  end
endmodule
bind edurv32_alu_a_select edurv32_alu_a_select_sva u_sva (.*);
module edurv32_alu_b_select_sva (input logic [31:0] rs2_data_i, imm_i, data_o, input logic sel_i);
  always_comb begin
    a_b_rs2: assert final (sel_i || data_o == rs2_data_i);
    a_b_imm: assert final (!sel_i || data_o == imm_i);
  end
endmodule
bind edurv32_alu_b_select edurv32_alu_b_select_sva u_sva (.*);
module edurv32_wb_select_sva (input logic [31:0] alu_result_i, link_i, imm_i, data_o, input logic [1:0] sel_i, input logic illegal_o);
  always_comb begin
    a_wb_alu:  assert final (sel_i != 2'd0 || (data_o == alu_result_i && !illegal_o));
    a_wb_link: assert final (sel_i != 2'd1 || (data_o == link_i && !illegal_o));
    a_wb_imm:  assert final (sel_i != 2'd2 || (data_o == imm_i && !illegal_o));
    a_wb_bad:  assert final (sel_i != 2'd3 || (data_o == 32'b0 && illegal_o));
  end
endmodule
bind edurv32_wb_select edurv32_wb_select_sva u_sva (.*);
