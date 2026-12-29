module edurv32_bank_1r1w (
  input  logic        clk_i,
  input  logic [4:0]  raddr_i,
  output logic [31:0] rdata_o,
  input  logic        we_i,
  input  logic [4:0]  waddr_i,
  input  logic [31:0] wdata_i
);
  logic [31:0] mem_q [0:31];
  always_ff @(posedge clk_i) if (we_i) mem_q[waddr_i] <= wdata_i;
  assign rdata_o = mem_q[raddr_i];
endmodule
