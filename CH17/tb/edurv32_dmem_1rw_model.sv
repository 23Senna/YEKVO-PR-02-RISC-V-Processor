// Data memory with one port. Read in the same cycle, write at the clock edge. Only a request may read or write.
module edurv32_dmem_1rw_model #(
  parameter int WORDS = 256
) (
  input  logic        clk_i,
  input  logic        req_i,
  input  logic        we_i,
  input  logic [31:0] addr_i,
  input  logic [31:0] wdata_i,
  input  logic [3:0]  be_i,
  output logic [31:0] rdata_o
);
  logic [31:0] words [0:WORDS-1];
  wire [$clog2(WORDS)-1:0] index = addr_i[$clog2(WORDS)+1:2];
  assign rdata_o = req_i && !we_i ? words[index] : 32'hBAD0BAD0;   // a wrong value without a read request
  always_ff @(posedge clk_i) if (req_i && we_i) for (int i = 0; i < 4; i++) if (be_i[i]) words[index][8*i +: 8] <= wdata_i[8*i +: 8];
endmodule
