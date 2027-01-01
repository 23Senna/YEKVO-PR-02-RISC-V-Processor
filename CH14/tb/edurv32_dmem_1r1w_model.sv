// Zero-wait data memory with one read port and one write port. A write is visible from the next cycle.
module edurv32_dmem_1r1w_model #(parameter int WORDS = 256) (
  input  logic        clk_i,
  input  logic [31:0] raddr_i,
  input  logic        read_i,
  output logic [31:0] rdata_o,
  input  logic [31:0] waddr_i,
  input  logic        write_i,
  input  logic [31:0] wdata_i,
  input  logic [3:0]  wstrb_i
);
  localparam int AW = $clog2(WORDS);
  logic [31:0]   words [0:WORDS-1];
  logic [AW-1:0] index;
  assign index   = waddr_i[AW+1:2];
  assign rdata_o = read_i ? words[raddr_i[AW+1:2]] : 32'hBAD0BAD0;   // wrong data without a read
  always_ff @(posedge clk_i) if (write_i) begin
    if (wstrb_i[0]) words[index][7:0]   <= wdata_i[7:0];
    if (wstrb_i[1]) words[index][15:8]  <= wdata_i[15:8];
    if (wstrb_i[2]) words[index][23:16] <= wdata_i[23:16];
    if (wstrb_i[3]) words[index][31:24] <= wdata_i[31:24];
  end
endmodule
