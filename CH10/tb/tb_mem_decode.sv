module tb_mem_decode;
  `include "tb_common.svh"
  logic [6:0] op; logic [2:0] f3; logic [1:0] cls, ec, size, es, st, et; logic u, eu; int fd;
  edurv32_mem_decode dut (.opcode_i(op), .funct3_i(f3), .is_load_o(cls[1]), .is_store_o(cls[0]), .size_o(size), .load_unsigned_o(u), .supported_o(st[1]), .illegal_o(st[0]));
  initial begin
    fd = $fopen("vec/decode_all.txt", "r");
    while ($fscanf(fd, "%h %d %b %d %d %b", op, f3, ec, es, eu, et) == 6) begin #1 chk(64'(cls), 64'(ec), $sformatf("opcode=%b f3=%b {load,store}", op, f3)); chk(64'({size, u}), 64'({es, eu}), $sformatf("opcode=%b f3=%b {size,unsigned}", op, f3)); chk(64'(st), 64'(et), $sformatf("opcode=%b f3=%b {supported,illegal}", op, f3)); end
    finish_test();
  end
endmodule
