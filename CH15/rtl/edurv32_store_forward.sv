// Word addresses. A load in MEM directly after a store to the same word: the store is still being written, so its bytes are given to the load.
module edurv32_store_forward (
  input  logic        read_i,
  input  logic [29:0] raddr_i,
  input  logic [31:0] rdata_i,
  input  logic        write_i,
  input  logic [29:0] waddr_i,
  input  logic [31:0] wdata_i,
  input  logic [3:0]  wstrb_i,
  output logic        hit_o,
  output logic [31:0] rdata_o
);
  assign hit_o = read_i && write_i && (raddr_i == waddr_i);
  always_comb begin
    rdata_o = rdata_i;
    for (int i = 0; i < 4; i++) if (hit_o && wstrb_i[i]) rdata_o[8*i +: 8] = wdata_i[8*i +: 8];
  end
endmodule
