// One stage boundary: a valid bit and its payload. Both update together, hold together, and reset together.
module edurv32_pipe_reg #(
  parameter int W = 32
) (
  input  logic         clk_i,
  input  logic         rst_ni,
  input  logic         en_i,
  input  logic         valid_i,
  input  logic [W-1:0] payload_i,
  output logic         valid_o,
  output logic [W-1:0] payload_o
);
  always_ff @(posedge clk_i or negedge rst_ni) begin
    if (!rst_ni) begin
      valid_o   <= 1'b0;
      payload_o <= '0;
    end else if (en_i) begin
      valid_o   <= valid_i;
      payload_o <= payload_i;
    end
  end
endmodule
