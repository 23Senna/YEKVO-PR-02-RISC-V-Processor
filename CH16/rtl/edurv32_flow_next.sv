// Next PC and next valid bits of the front stages. Priority: reset (in the registers), stop, redirect, stall, normal advance.
module edurv32_flow_next (
  input  logic [31:0] pc_i,
  input  logic        fetch_valid_i,
  input  logic        if_id_valid_i,
  input  logic        id_ex_valid_i,
  input  logic        stall_i,
  input  logic        redirect_i,
  input  logic [31:0] target_i,
  input  logic        stop_i,
  input  logic [31:0] stop_pc_i,
  input  logic        kill_if_i,
  input  logic        kill_id_i,
  input  logic        kill_ex_i,
  output logic [31:0] next_pc_o,
  output logic        if_id_en_o,
  output logic        if_id_valid_o,
  output logic        id_ex_valid_o,
  output logic        ex_mem_valid_o
);
  always_comb begin
    next_pc_o = fetch_valid_i ? pc_i + 32'd4 : pc_i;
    if (stall_i)    next_pc_o = pc_i;
    if (redirect_i) next_pc_o = target_i;
    if (stop_i)     next_pc_o = stop_pc_i;
  end
  // A waiting instruction in ID that is removed must not stay in IF/ID, so the register is written although stall_i = 1.
  assign if_id_en_o     = !stall_i || kill_id_i;
  assign if_id_valid_o  = fetch_valid_i && !kill_if_i;
  assign id_ex_valid_o  = if_id_valid_i && !stall_i && !kill_id_i;
  assign ex_mem_valid_o = id_ex_valid_i && !kill_ex_i;
endmodule
