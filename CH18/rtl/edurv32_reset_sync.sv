// The reset starts at once and ends after two clock edges. The registers start with 0, so the system is in reset after configuration.
module edurv32_reset_sync (
  input  logic clk_i,
  input  logic ext_rst_ni,
  output logic rst_no
);
  logic [1:0] sync_q = 2'b00;
  always_ff @(posedge clk_i or negedge ext_rst_ni)
    if (!ext_rst_ni) sync_q <= 2'b00;
    else             sync_q <= {sync_q[0], 1'b1};
  assign rst_no = sync_q[1];
endmodule
