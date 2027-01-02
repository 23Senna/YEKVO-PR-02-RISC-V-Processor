// Control-hazard responsibility (Chapter 16): qualified redirect from EX, stop from MEM and removal of all younger instructions. It owns no state.
module edurv32_core_redirect (
  input  logic        ex_valid_i,
  input  logic        ex_permitted_i,
  input  logic        ex_taken_i,
  input  logic [31:0] ex_pc_i,
  input  logic [31:0] ex_target_i,
  input  logic        mem_valid_i,
  input  logic        mem_accept_i,      // the instruction in MEM has a supported final status
  output logic        redirect_o,
  output logic [31:0] owner_pc_o,
  output logic [31:0] target_o,
  output logic        stop_o,
  output logic        kill_if_o,
  output logic        kill_id_o,
  output logic        kill_ex_o
);
  assign stop_o = mem_valid_i && !mem_accept_i;
  edurv32_redirect_qualify u_qualify (.valid_i(ex_valid_i), .permitted_i(ex_permitted_i), .older_stop_i(stop_o), .candidate_i(ex_taken_i), .pc_i(ex_pc_i), .target_i(ex_target_i), .redirect_o(redirect_o), .owner_pc_o(owner_pc_o), .target_o(target_o));
  edurv32_kill_gen u_kill (.redirect_i(redirect_o), .stop_i(stop_o), .kill_if_o(kill_if_o), .kill_id_o(kill_id_o), .kill_ex_o(kill_ex_o));
endmodule
