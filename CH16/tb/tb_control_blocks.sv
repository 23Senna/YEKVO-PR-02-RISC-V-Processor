// Block tests of Chapter 16: redirect qualifier, kill generator, next PC and next valid bits.
module tb_redirect;
  `include "tb_common.svh"
  logic [3:0] f = 0; logic [31:0] pc = 0, t = 0, opc, tgt; logic r, e; int fd, k = 0;
  edurv32_redirect_qualify dut (.valid_i(f[3]), .permitted_i(f[2]), .older_stop_i(f[1]), .candidate_i(f[0]), .pc_i(pc), .target_i(t), .redirect_o(r), .owner_pc_o(opc), .target_o(tgt));
  initial begin fd = $fopen("vec/redirect.txt", "r"); while ($fscanf(fd, "%b %h %h %b", f, pc, t, e) == 4) begin #1; k++; chk(64'(r), 64'(e), $sformatf("valid=%b permitted=%b older_stop=%b candidate=%b redirect", f[3], f[2], f[1], f[0])); chk({opc, tgt}, {pc, t}, "owner PC and target of the same instruction"); #1; end chk(64'(k), 64'd1024, "vector file read"); finish_test(); end
endmodule
module tb_kill;
  `include "tb_common.svh"
  logic [4:0] occ = 0, e; logic [1:0] a = 0; logic ki, kd, kx; int fd, k = 0;
  edurv32_kill_gen dut (.redirect_i(a[1]), .stop_i(a[0]), .kill_if_o(ki), .kill_id_o(kd), .kill_ex_o(kx));
  initial begin fd = $fopen("vec/kill.txt", "r"); while ($fscanf(fd, "%b %b %b", occ, a, e) == 3) begin #1; k++; chk(64'(occ & {ki, kd, kx, 2'b00}), 64'(e), $sformatf("occupied IF,ID,EX,MEM,WB=%b redirect,stop=%b removed", occ, a)); #1; end chk(64'(k), 64'd72, "vector file read"); finish_test(); end
endmodule
module tb_flow_next;
  `include "tb_common.svh"
  logic [5:0] f = 0; logic [31:0] pc = 0, t = 0, own = 0, n, en; logic [3:0] o; logic e3, e2, e1, e0; wire [3:0] e = {e3, e2, e1, e0}; logic ki, kd, kx; int fd, k = 0;
  edurv32_kill_gen u_kill (.redirect_i(f[1]), .stop_i(f[0]), .kill_if_o(ki), .kill_id_o(kd), .kill_ex_o(kx));
  edurv32_flow_next dut (.pc_i(pc), .fetch_valid_i(f[5]), .if_id_valid_i(f[4]), .id_ex_valid_i(f[3]), .stall_i(f[2]), .redirect_i(f[1]), .target_i(t), .stop_i(f[0]), .stop_pc_i(own), .kill_if_i(ki), .kill_id_i(kd), .kill_ex_i(kx),
    .next_pc_o(n), .if_id_en_o(o[3]), .if_id_valid_o(o[2]), .id_ex_valid_o(o[1]), .ex_mem_valid_o(o[0]));
  initial begin fd = $fopen("vec/next.txt", "r"); while ($fscanf(fd, "%b %h %h %h %h %b %b %b %b", f, pc, t, own, en, e3, e2, e1, e0) == 9) begin #1; k++; chk(64'(n), 64'(en), $sformatf("fetch,ID,EX=%b stall=%b redirect=%b stop=%b next PC", f[5:3], f[2], f[1], f[0])); chk(64'(o), 64'(e), $sformatf("fetch,ID,EX=%b stall=%b redirect=%b stop=%b write IF/ID, next valid of ID,EX,MEM", f[5:3], f[2], f[1], f[0])); #1; end chk(64'(k), 64'd1024, "vector file read"); finish_test(); end
endmodule
