module tb_mem_path;
  `include "tb_common.svh"
  logic [1:0] cls, size, rq, er; logic s, mis, em; logic [31:0] ea, a, e; int fd;
  edurv32_mem_path dut (.is_load_i(cls[1]), .is_store_i(cls[0]), .supported_i(s), .size_i(size), .effective_addr_i(ea), .mem_addr_o(a), .mem_read_o(rq[1]), .mem_write_o(rq[0]), .access_misaligned_o(mis));
  initial begin
    fd = $fopen("vec/path.txt", "r");
    while ($fscanf(fd, "%b %d %d %h %h %b %d", cls, s, size, ea, e, er, em) == 7) begin #1 chk(64'(a), 64'(e), $sformatf("address=%h port address", ea)); chk(64'(rq), 64'(er), $sformatf("{load,store}=%b size=%0d address=%h {read,write}", cls, size, ea)); chk(64'(mis), 64'(em), $sformatf("{load,store}=%b size=%0d address=%h misaligned", cls, size, ea)); end
    size = 3; cls = 2'b10; s = 1; #1 chk(64'(rq), 0, "reserved size makes no request"); finish_test();
  end
endmodule
