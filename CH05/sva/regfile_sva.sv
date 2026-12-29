module edurv32_regfile_sva (input logic clk_i, input logic [4:0] raddr1_i, raddr2_i, input logic [31:0] rdata1_o, rdata2_o, input logic we_i, input logic [4:0] waddr_i, input logic [31:0] wdata_i);
  a_x0_port1: assert property (@(posedge clk_i) raddr1_i == 5'd0 |-> rdata1_o == 32'd0);
  a_x0_port2: assert property (@(posedge clk_i) raddr2_i == 5'd0 |-> rdata2_o == 32'd0);
  a_same:     assert property (@(posedge clk_i) raddr1_i == raddr2_i |-> rdata1_o == rdata2_o);
  a_write:    assert property (@(posedge clk_i) we_i && waddr_i != 5'd0 && waddr_i == raddr1_i ##1 raddr1_i == $past(raddr1_i) |-> rdata1_o == $past(wdata_i));
  a_hold:     assert property (@(posedge clk_i) !we_i ##1 raddr1_i == $past(raddr1_i) |-> rdata1_o == $past(rdata1_o));
  a_known:    assert property (@(posedge clk_i) !$isunknown({we_i, waddr_i, raddr1_i, raddr2_i}));
endmodule
bind edurv32_regfile edurv32_regfile_sva u_sva (.*);
