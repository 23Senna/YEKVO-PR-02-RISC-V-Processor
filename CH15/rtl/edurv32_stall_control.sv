// Load-use stall: the reader waits in ID for one cycle, an empty slot goes into ID/EX, older instructions continue.
module edurv32_stall_control (
  input  logic       if_id_valid_i,
  input  logic       use_rs1_i,
  input  logic       use_rs2_i,
  input  logic [4:0] rs1_i,
  input  logic [4:0] rs2_i,
  input  logic       id_ex_valid_i,
  input  logic       id_ex_load_i,
  input  logic [4:0] id_ex_rd_i,
  output logic       stall_o,
  output logic       pc_en_o,
  output logic       if_id_en_o,
  output logic       id_ex_valid_o
);
  logic need_rs1, need_rs2;
  edurv32_hazard_compare u_rs1 (.use_i(use_rs1_i), .rs_i(rs1_i), .valid_i(id_ex_valid_i), .permitted_i(1'b1), .write_i(id_ex_load_i), .rd_i(id_ex_rd_i), .match_o(need_rs1));
  edurv32_hazard_compare u_rs2 (.use_i(use_rs2_i), .rs_i(rs2_i), .valid_i(id_ex_valid_i), .permitted_i(1'b1), .write_i(id_ex_load_i), .rd_i(id_ex_rd_i), .match_o(need_rs2));
  assign stall_o       = if_id_valid_i && (need_rs1 || need_rs2);
  assign pc_en_o       = !stall_o;
  assign if_id_en_o    = !stall_o;
  assign id_ex_valid_o = if_id_valid_i && !stall_o;
endmodule
