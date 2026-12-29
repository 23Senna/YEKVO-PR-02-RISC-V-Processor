module tb_rf_alu_slice;
  `include "tb_common.svh"
  logic clk = 0, we = 0, z, n, c, v, ill, ez, en, ec, ev, ei; logic [4:0] rs1 = 0, rs2 = 0, wa = 0; logic [31:0] wd = 0, d1, d2, r, e1, e2, er; logic [3:0] op = 0; int fd, fo, w, k = 0;
  always #5 clk = ~clk;
  edurv32_rf_alu_slice dut (.clk_i(clk), .rs1_addr_i(rs1), .rs2_addr_i(rs2), .rf_we_i(we), .rf_waddr_i(wa), .rf_wdata_i(wd), .operation_i(op), .rs1_data_o(d1), .rs2_data_o(d2),
    .result_o(r), .zero_o(z), .negative_o(n), .carry_o(c), .overflow_o(v), .illegal_o(ill));
  initial begin
    fd = $fopen("vec/slice.txt", "r"); fo = $fopen("slice_trace.csv", "w"); $fwrite(fo, "step,write,rs1,rs2,op,rs1_data,rs2_data,result,zero,illegal\n");
    while ($fscanf(fd, "%d %d %h %d %d %h %h %h %h %b %b %b %b %b", w, wa, wd, rs1, rs2, op, e1, e2, er, ez, en, ec, ev, ei) == 14) begin
      we = w[0]; @(posedge clk); #1;
      chk(64'(d1), 64'(e1), $sformatf("rs1=x%0d data", rs1)); chk(64'(d2), 64'(e2), $sformatf("rs1=x%0d rs2=x%0d rs2 data", rs1, rs2));
      chk(64'({r, z, n, c, v, ill}), 64'({er, ez, en, ec, ev, ei}), $sformatf("op=%h x%0d,x%0d {result,z,n,c,v,illegal}", op, rs1, rs2));
      if (k < 40) $fwrite(fo, "%0d,%s,x%0d,x%0d,%h,%h,%h,%h,%b,%b\n", k, we ? $sformatf("x%0d=%h", wa, wd) : "-", rs1, rs2, op, d1, d2, r, z, ill);
      k++; @(negedge clk); #1;
    end
    $fclose(fo); finish_test();
  end
endmodule
