// The store unit writes a real word of the teaching memory, so the untouched bytes are checked too.
module tb_store_unit;
  `include "tb_common.svh"
  logic clk = 0, we = 0, re = 0; logic [31:0] rs2, wdata, ed, before, after, rdata; logic [3:0] strb, es; logic [1:0] off, size; int fd, n = 0;
  edurv32_store_unit dut (.rs2_data_i(rs2), .byte_offset_i(off), .size_i(size), .mem_wdata_o(wdata), .mem_wstrb_o(strb));
  edurv32_teaching_memory u_mem (.clk_i(clk), .addr_i(32'(n % 1024) * 4), .read_i(re), .write_i(we), .wdata_i(wdata), .wstrb_i(strb), .rdata_o(rdata));
  initial begin
    fd = $fopen("vec/store.txt", "r");
    while ($fscanf(fd, "%h %d %d %h %h %h %h", rs2, off, size, ed, es, before, after) == 7) begin
      u_mem.mem_q[n % 1024] = before; #1 chk(64'(wdata), 64'(ed), $sformatf("rs2=%h offset=%0d size=%0d write data", rs2, off, size)); chk(64'(strb), 64'(es), $sformatf("rs2=%h offset=%0d size=%0d strobes", rs2, off, size));
      clk = 1; #1 clk = 0; re = 1; #1 chk(64'(rdata), 64'(before), "no write without request"); re = 0; we = 1; #1 clk = 1; #1 clk = 0; we = 0; re = 1; #1 chk(64'(rdata), 64'(after), $sformatf("rs2=%h offset=%0d size=%0d memory word", rs2, off, size)); re = 0; n++;
    end
    size = 3; #1 chk(64'({wdata, strb}), 0, "reserved size writes nothing"); finish_test();
  end
endmodule
