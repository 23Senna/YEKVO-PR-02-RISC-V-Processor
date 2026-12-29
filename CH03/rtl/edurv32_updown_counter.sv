// Priority: reset, then enable, then direction.
module edurv32_updown_counter #(
  parameter int unsigned WIDTH = 4
) (
  input  logic             clk_i,
  input  logic             reset_i,
  input  logic             enable_i,
  input  logic             up_i,
  output logic [WIDTH-1:0] count_o
);
  always_ff @(posedge clk_i) begin
    if (reset_i)       count_o <= '0;
    else if (enable_i) count_o <= up_i ? count_o + WIDTH'(1) : count_o - WIDTH'(1);
  end
endmodule
