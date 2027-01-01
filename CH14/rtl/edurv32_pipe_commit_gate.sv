// The only place where an instruction gets permission to change a register or memory.
module edurv32_pipe_commit_gate (
  input  logic       valid_i,
  input  logic       illegal_i,
  input  logic       deferred_i,
  input  logic       access_misaligned_i,
  input  logic       target_misaligned_i,
  input  logic       rf_write_i,
  input  logic [4:0] rd_i,
  input  logic       store_i,
  output logic       commit_ok_o,
  output logic       rf_we_o,
  output logic       mem_we_o
);
  assign commit_ok_o = valid_i && !illegal_i && !deferred_i && !access_misaligned_i && !target_misaligned_i;
  assign rf_we_o     = commit_ok_o && rf_write_i && (rd_i != 5'd0);
  assign mem_we_o    = commit_ok_o && store_i;
endmodule
