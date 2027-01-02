// Block tests of Chapter 15: source use with comparator, forwarding with operand muxes, stall control, store to load.
module tb_source_compare;
  `include "tb_common.svh"
  logic [6:0] op = 0; logic sup = 0, use_i = 0, v = 0, p = 0, w = 0, m, em; logic [4:0] rs = 0, rd = 0; logic [1:0] u, eu; int fd, k = 0;
  edurv32_source_use u_use (.opcode_i(op), .supported_i(sup), .use_rs1_o(u[1]), .use_rs2_o(u[0]));
  edurv32_hazard_compare u_cmp (.use_i(use_i), .rs_i(rs), .valid_i(v), .permitted_i(p), .write_i(w), .rd_i(rd), .match_o(m));
  initial begin
    fd = $fopen("vec/source_use.txt", "r"); while ($fscanf(fd, "%h %b %b", op, sup, eu) == 3) begin #1; k++; chk(64'(u), 64'(eu), $sformatf("opcode=%b supported=%b use_rs1,use_rs2", op, sup)); #1; end
    fd = $fopen("vec/compare.txt", "r"); while ($fscanf(fd, "%1b%1b%1b%1b %h %h %b", use_i, v, p, w, rs, rd, em) == 7) begin #1; k++; chk(64'(m), 64'(em), $sformatf("use=%b valid=%b permitted=%b write=%b rs=%0d rd=%0d match", use_i, v, p, w, rs, rd)); #1; end
    chk(64'(k), 64'd16640, "vector files read"); finish_test();
  end
endmodule
module tb_forward;
  `include "tb_common.svh"
  logic [1:0] u = 0, sa, sb, ea, eb; logic [4:0] a = 0, b = 0, d1 = 0, d2 = 0; logic [3:0] f1 = 0; logic [2:0] f2 = 0; logic [31:0] ra = 0, rb = 0, wb = 0, ex = 0, va, vb, xa, xb; int fd, k = 0;
  edurv32_forward_select dut (.use_rs1_i(u[1]), .use_rs2_i(u[0]), .rs1_i(a), .rs2_i(b), .ex_mem_valid_i(f1[3]), .ex_mem_permitted_i(f1[2]), .ex_mem_write_i(f1[1]), .ex_mem_ready_i(f1[0]), .ex_mem_rd_i(d1), .mem_wb_valid_i(f2[2]), .mem_wb_permitted_i(f2[1]), .mem_wb_write_i(f2[0]), .mem_wb_rd_i(d2), .sel_a_o(sa), .sel_b_o(sb));
  edurv32_operand_mux u_a (.sel_i(sa), .id_ex_i(ra), .mem_wb_i(wb), .ex_mem_i(ex), .value_o(va)); edurv32_operand_mux u_b (.sel_i(sb), .id_ex_i(rb), .mem_wb_i(wb), .ex_mem_i(ex), .value_o(vb));
  initial begin
    fd = $fopen("vec/forward.txt", "r");
    while ($fscanf(fd, "%b %h %h %b %h %b %h %h %h %h %h %b %b %h %h", u, a, b, f1, d1, f2, d2, ra, rb, wb, ex, ea, eb, xa, xb) == 15) begin
      #1; k++; chk(64'({sa, sb}), 64'({ea, eb}), $sformatf("rs1=%0d rs2=%0d EX/MEM rd=%0d flags=%b MEM/WB rd=%0d flags=%b select", a, b, d1, f1, d2, f2)); chk(64'(va), 64'(xa), $sformatf("operand A, rs1=%0d", a)); chk(64'(vb), 64'(xb), $sformatf("operand B, rs2=%0d", b)); #1;
    end
    chk(64'(k), 64'd10240, "vector file read"); finish_test();
  end
endmodule
module tb_stall;
  `include "tb_common.svh"
  logic [4:0] f = 0, a = 0, b = 0, d = 0; logic [3:0] o, e; int fd, k = 0;
  edurv32_stall_control dut (.if_id_valid_i(f[4]), .use_rs1_i(f[3]), .use_rs2_i(f[2]), .rs1_i(a), .rs2_i(b), .id_ex_valid_i(f[1]), .id_ex_load_i(f[0]), .id_ex_rd_i(d), .stall_o(o[3]), .pc_en_o(o[2]), .if_id_en_o(o[1]), .id_ex_valid_o(o[0]));
  initial begin fd = $fopen("vec/stall.txt", "r"); while ($fscanf(fd, "%b %h %h %h %b", f, a, b, d, e) == 5) begin #1; k++; chk(64'(o), 64'(e), $sformatf("flags=%b rs1=%0d rs2=%0d load rd=%0d stall,pc_en,if_id_en,id_ex_valid", f, a, b, d)); #1; end chk(64'(k), 64'd4000, "vector file read"); finish_test(); end
endmodule
module tb_store_forward;
  `include "tb_common.svh"
  logic rd = 0, wr = 0, hit, eh; logic [29:0] a = 0, b = 0; logic [3:0] s = 0; logic [31:0] m = 0, d = 0, q, e; int fd, k = 0;
  edurv32_store_forward dut (.read_i(rd), .raddr_i(a), .rdata_i(m), .write_i(wr), .waddr_i(b), .wdata_i(d), .wstrb_i(s), .hit_o(hit), .rdata_o(q));
  initial begin fd = $fopen("vec/store_forward.txt", "r"); while ($fscanf(fd, "%1b%1b %h %h %b %h %h %b %h", rd, wr, a, b, s, m, d, eh, e) == 9) begin #1; k++; chk(64'(hit), 64'(eh), $sformatf("read=%b write=%b load=%h store=%h hit", rd, wr, a, b)); chk(64'(q), 64'(e), $sformatf("strobe=%b word for the load", s)); #1; end chk(64'(k), 64'd4000, "vector file read"); finish_test(); end
endmodule
