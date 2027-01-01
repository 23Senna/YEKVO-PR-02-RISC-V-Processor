// Block tests: controller (every state code and input), controller with waits, temporary registers, commit gate.
module tb_controller;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 0; logic [2:0] i = 0, ph, s, n; logic [6:0] o, e; int fd, k;
  edurv32_mc_controller dut (.clk_i(clk), .rst_ni(rst_n), .is_memory_i(i[2]), .early_unhandled_i(i[1]), .mem_complete_i(i[0]), .phase_o(ph), .ir_we_o(o[6]), .operand_we_o(o[5]), .exec_we_o(o[4]), .mem_phase_o(o[3]), .mdr_we_o(o[2]), .commit_o(o[1]), .invalid_state_o(o[0]));
  initial begin
    rst_n = 1; #1 rst_n = 0; #1 chk(64'(ph), 0, "reset state"); rst_n = 1; fd = $fopen("vec/controller.txt", "r");
    while ($fscanf(fd, "%d %b %d %b", s, i, n, e) == 4) begin
      dut.state_q <= s; #2; chk(64'(ph), 64'(s), "state set"); chk(64'(o), 64'(e), $sformatf("outputs state=%0d inputs=%b", s, i)); clk = 1; #2; chk(64'(ph), 64'(n), $sformatf("next state from=%0d inputs=%b", s, i)); clk = 0; #2;
    end
    finish_test();
  end
endmodule
module tb_controller_run;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 0; logic [2:0] i = 0, ph, s; logic [6:0] o, e; int fd, k = 0;
  always #5 clk = ~clk;
  edurv32_mc_controller dut (.clk_i(clk), .rst_ni(rst_n), .is_memory_i(i[2]), .early_unhandled_i(i[1]), .mem_complete_i(i[0]), .phase_o(ph), .ir_we_o(o[6]), .operand_we_o(o[5]), .exec_we_o(o[4]), .mem_phase_o(o[3]), .mdr_we_o(o[2]), .commit_o(o[1]), .invalid_state_o(o[0]));
  initial begin
    repeat (2) @(negedge clk); rst_n = 1; fd = $fopen("vec/controller_run.txt", "r");
    while ($fscanf(fd, "%b %d %b", i, s, e) == 3) begin #1; chk(64'(ph), 64'(s), $sformatf("state, cycle %0d", k)); chk(64'(o), 64'(e), $sformatf("outputs, cycle %0d", k)); k++; @(negedge clk); end
    chk(64'(k > 1000), 1, "vector file read"); finish_test();
  end
endmodule
module state_test #(parameter bit BACK = 0) ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 0, v, c; logic [4:0] e = 0; logic [31:0] d [0:7]; logic [31:0] x [0:8]; logic [31:0] ir, pc, a, b, imm, ex, mdr; int fd, k = 0;
  always #5 clk = ~clk;
  edurv32_mc_state dut (.clk_i(clk), .rst_ni(rst_n), .ir_we_i(e[4]), .operand_we_i(e[3]), .exec_we_i(e[2]), .mdr_we_i(e[1]), .release_i(e[0]), .instr_i(d[0]), .pc_i(d[1]), .rs1_value_i(d[2]), .rs2_value_i(d[3]), .imm_i(d[4]), .exec_value_i(d[5]), .cond_i(d[6][0]), .mem_rdata_i(d[7]),
    .instr_valid_q(v), .instr_q(ir), .instr_pc_q(pc), .a_q(a), .b_q(b), .imm_q(imm), .exec_q(ex), .cond_q(c), .mdr_q(mdr));
  initial begin
    for (int i = 0; i < 8; i++) d[i] = 0; repeat (2) @(negedge clk); chk(64'(v), 0, "valid in reset"); rst_n = 1; fd = $fopen("vec/state.txt", "r");
    while ($fscanf(fd, "%b %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h", e, d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7], x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8]) == 18) begin
      @(negedge clk); k++;
      if (!BACK) begin chk(64'(v), 64'(x[0]), $sformatf("valid, cycle %0d", k)); chk(64'(ir), 64'(x[1]), $sformatf("instr_q, cycle %0d", k)); chk(64'(pc), 64'(x[2]), $sformatf("instr_pc_q, cycle %0d", k)); chk(64'(a), 64'(x[3]), $sformatf("a_q, cycle %0d", k)); chk(64'(b), 64'(x[4]), $sformatf("b_q, cycle %0d", k)); chk(64'(imm), 64'(x[5]), $sformatf("imm_q, cycle %0d", k)); end
      else begin chk(64'(ex), 64'(x[6]), $sformatf("exec_q, cycle %0d", k)); chk(64'(c), 64'(x[7]), $sformatf("cond_q, cycle %0d", k)); chk(64'(mdr), 64'(x[8]), $sformatf("mdr_q, cycle %0d", k)); end
    end
    chk(64'(k > 1000), 1, "vector file read"); finish_test();
  end
endmodule
module tb_state_front; state_test #(.BACK(0)) t (); endmodule
module tb_state_back;  state_test #(.BACK(1)) t (); endmodule
module tb_gate;
  `include "tb_common.svh"
  logic [3:0] i = 0; logic [2:0] o, e; int fd;
  edurv32_mc_commit_gate dut (.commit_i(i[3]), .accept_i(i[2]), .rf_write_i(i[1]), .store_i(i[0]), .rf_we_o(o[2]), .mem_write_o(o[1]), .pc_we_o(o[0]));
  initial begin fd = $fopen("vec/gate.txt", "r"); while ($fscanf(fd, "%b %b", i, e) == 2) begin #5; chk(64'(o), 64'(e), $sformatf("commit,accept,rf,store=%b", i)); #5; end finish_test(); end
endmodule
