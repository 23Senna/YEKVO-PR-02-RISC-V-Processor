module tb_control_flow;
  `include "tb_common.svh"
  logic [31:0] pc, a, b, imm, nxt, link, en, el; logic [2:0] f3; logic br, jal, jalr, taken, redir, mis, ill, et, er, em, ei; int fd;
  edurv32_control_flow dut (.pc_i(pc), .rs1_i(a), .rs2_i(b), .imm_i(imm), .funct3_i(f3), .is_branch_i(br), .is_jal_i(jal), .is_jalr_i(jalr), .next_pc_o(nxt), .link_o(link),
    .branch_taken_o(taken), .redirect_o(redir), .target_misaligned_o(mis), .illegal_o(ill));
  initial begin
    fd = $fopen("vec/flow.txt", "r");
    while ($fscanf(fd, "%h %h %h %h %b %b %b %b %h %h %b %b %b %b", pc, a, b, imm, f3, br, jal, jalr, en, el, et, er, em, ei) == 14) begin
      #1; chk(64'(nxt), 64'(en), $sformatf("pc=%h rs1=%h imm=%h f3=%b class=%b%b%b next", pc, a, imm, f3, br, jal, jalr)); chk(64'(link), 64'(el), $sformatf("pc=%h link", pc));
      chk(64'({taken, redir, mis, ill}), 64'({et, er, em, ei}), $sformatf("pc=%h f3=%b class=%b%b%b {taken,redirect,misaligned,illegal}", pc, f3, br, jal, jalr));
    end
    finish_test();
  end
endmodule
