// Zero-wait teaching memory: 1024 words, combinational read, byte-enabled write at the clock edge.
module edurv32_teaching_memory (
  input  logic        clk_i,
  input  logic [31:0] addr_i,
  input  logic        read_i,
  input  logic        write_i,
  input  logic [31:0] wdata_i,
  input  logic [3:0]  wstrb_i,
  output logic [31:0] rdata_o
);
  logic [31:0] mem_q [0:1023];
  logic [9:0]  index;
  logic        unused;
  assign index   = addr_i[11:2];
  assign unused  = ^{addr_i[31:12], addr_i[1:0]};
  assign rdata_o = read_i ? mem_q[index] : 32'b0;
  always_ff @(posedge clk_i) begin
    if (write_i && wstrb_i[0]) mem_q[index][7:0]   <= wdata_i[7:0];
    if (write_i && wstrb_i[1]) mem_q[index][15:8]  <= wdata_i[15:8];
    if (write_i && wstrb_i[2]) mem_q[index][23:16] <= wdata_i[23:16];
    if (write_i && wstrb_i[3]) mem_q[index][31:24] <= wdata_i[31:24];
  end
endmodule
