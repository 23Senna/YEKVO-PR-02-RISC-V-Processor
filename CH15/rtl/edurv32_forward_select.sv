// Selects the value of both EX operands: 00 = ID/EX register, 01 = MEM/WB, 10 = EX/MEM. The younger producer (EX/MEM) wins.
module edurv32_forward_select (
  input  logic       use_rs1_i,
  input  logic       use_rs2_i,
  input  logic [4:0] rs1_i,
  input  logic [4:0] rs2_i,
  input  logic       ex_mem_valid_i,
  input  logic       ex_mem_permitted_i,
  input  logic       ex_mem_write_i,
  input  logic       ex_mem_ready_i,      // 0 for a load: its value does not exist yet
  input  logic [4:0] ex_mem_rd_i,
  input  logic       mem_wb_valid_i,
  input  logic       mem_wb_permitted_i,
  input  logic       mem_wb_write_i,
  input  logic [4:0] mem_wb_rd_i,
  output logic [1:0] sel_a_o,
  output logic [1:0] sel_b_o
);
  logic a_young, a_old, b_young, b_old;
  edurv32_hazard_compare u_a_young (.use_i(use_rs1_i), .rs_i(rs1_i), .valid_i(ex_mem_valid_i), .permitted_i(ex_mem_permitted_i), .write_i(ex_mem_write_i), .rd_i(ex_mem_rd_i), .match_o(a_young));
  edurv32_hazard_compare u_a_old   (.use_i(use_rs1_i), .rs_i(rs1_i), .valid_i(mem_wb_valid_i), .permitted_i(mem_wb_permitted_i), .write_i(mem_wb_write_i), .rd_i(mem_wb_rd_i), .match_o(a_old));
  edurv32_hazard_compare u_b_young (.use_i(use_rs2_i), .rs_i(rs2_i), .valid_i(ex_mem_valid_i), .permitted_i(ex_mem_permitted_i), .write_i(ex_mem_write_i), .rd_i(ex_mem_rd_i), .match_o(b_young));
  edurv32_hazard_compare u_b_old   (.use_i(use_rs2_i), .rs_i(rs2_i), .valid_i(mem_wb_valid_i), .permitted_i(mem_wb_permitted_i), .write_i(mem_wb_write_i), .rd_i(mem_wb_rd_i), .match_o(b_old));
  // A younger producer without a ready value never gives way to an older one. The stall makes this case impossible in the core.
  always_comb begin
    if (a_young)    sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00;
    else if (a_old) sel_a_o = 2'b01;
    else            sel_a_o = 2'b00;
    if (b_young)    sel_b_o = ex_mem_ready_i ? 2'b10 : 2'b00;
    else if (b_old) sel_b_o = 2'b01;
    else            sel_b_o = 2'b00;
  end
endmodule
