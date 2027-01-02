// Writable memory with one byte enable for each byte of the word. Read in the same cycle, write at the clock edge.
module edurv32_ram_be #(parameter int WORD_BITS = 8) (
  input  logic                 clk_i,
  input  logic                 sel_i,
  input  logic                 we_i,
  input  logic [WORD_BITS-1:0] index_i,
  input  logic [3:0]           be_i,
  input  logic [31:0]          wdata_i,
  output logic [31:0]          rdata_o
);
  logic [31:0] words [0:(1 << WORD_BITS) - 1];
  assign rdata_o = words[index_i];
  always_ff @(posedge clk_i)
    if (sel_i && we_i) begin
      if (be_i[0]) words[index_i][7:0]   <= wdata_i[7:0];
      if (be_i[1]) words[index_i][15:8]  <= wdata_i[15:8];
      if (be_i[2]) words[index_i][23:16] <= wdata_i[23:16];
      if (be_i[3]) words[index_i][31:24] <= wdata_i[31:24];
    end
endmodule
