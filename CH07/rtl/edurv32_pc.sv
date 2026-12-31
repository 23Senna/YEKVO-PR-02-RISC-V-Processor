module edurv32_pc (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic [31:0] next_pc_i,
  output logic [31:0] pc_o
);
  always_ff @(posedge clk_i or negedge rst_ni) begin
    if (!rst_ni) pc_o <= 32'h0000_0000;
    else         pc_o <= next_pc_i;
  end
endmodule
