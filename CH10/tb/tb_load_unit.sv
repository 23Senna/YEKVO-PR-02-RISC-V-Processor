module tb_load_unit;
  `include "tb_common.svh"
  logic [31:0] rdata, y, e; logic [1:0] off, size; logic u; int fd;
  edurv32_load_unit dut (.mem_rdata_i(rdata), .byte_offset_i(off), .size_i(size), .unsigned_i(u), .load_data_o(y));
  initial begin
    fd = $fopen("vec/load.txt", "r");
    while ($fscanf(fd, "%h %d %d %d %h", rdata, off, size, u, e) == 5) begin #1 chk(64'(y), 64'(e), $sformatf("word=%h offset=%0d size=%0d unsigned=%0d", rdata, off, size, u)); end
    rdata = 32'hA1B2C3D4; for (int i = 0; i < 32; i++) begin {off, size, u} = 5'(i); #1 chk(64'(^y === 1'bx), 0, "known output"); end
    finish_test();
  end
endmodule
