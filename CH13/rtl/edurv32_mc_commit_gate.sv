// A register write, a store and a PC update need both: the COMMIT phase and an accepted instruction.
module edurv32_mc_commit_gate (
  input  logic commit_i,
  input  logic accept_i,
  input  logic rf_write_i,
  input  logic store_i,
  output logic rf_we_o,
  output logic mem_write_o,
  output logic pc_we_o
);
  assign pc_we_o     = commit_i && accept_i;
  assign rf_we_o     = pc_we_o && rf_write_i;
  assign mem_write_o = pc_we_o && store_i;
endmodule
