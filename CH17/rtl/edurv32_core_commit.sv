// Commit responsibility: permission, number and value of the register write, and the commit record, all from one instruction in MEM/WB.
module edurv32_core_commit (
  input  logic        valid_i,
  input  logic [4:0]  status_i,     // supported, deferred, illegal, access misaligned, target misaligned
  input  logic        rf_write_i,
  input  logic        store_i,
  input  logic [4:0]  rd_i,         // of the same instruction
  input  logic [31:0] data_i,
  output logic        permitted_o,
  output logic        rf_we_o,
  output logic [4:0]  rf_waddr_o,
  output logic [31:0] rf_wdata_o,
  output logic        store_o,      // this instruction has written the memory
  output logic [4:0]  status_o
);
  edurv32_pipe_commit_gate u_gate (
    .valid_i(valid_i), .illegal_i(status_i[2]), .deferred_i(status_i[3]), .access_misaligned_i(status_i[1]), .target_misaligned_i(status_i[0]),
    .rf_write_i(rf_write_i), .rd_i(rd_i), .store_i(store_i), .commit_ok_o(permitted_o), .rf_we_o(rf_we_o), .mem_we_o(store_o)
  );
  assign rf_waddr_o = rd_i;
  assign rf_wdata_o = data_i;
  assign status_o   = valid_i ? status_i : 5'b00000;
endmodule
