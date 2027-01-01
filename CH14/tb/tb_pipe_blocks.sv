// Block tests: pipeline register, the two front boundaries, the two back boundaries, commit gate.
module tb_pipe_reg;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, en = 0, v = 0, vo, ev; logic [31:0] p = 0, po, ep; int fd, k = 0;
  always #5 clk = ~clk;
  edurv32_pipe_reg #(.W(32)) dut (.clk_i(clk), .rst_ni(rst_n), .en_i(en), .valid_i(v), .payload_i(p), .valid_o(vo), .payload_o(po));
  initial begin
    #2 rst_n = 0; #1 chk(64'(vo), 0, "valid in reset"); fd = $fopen("vec/pipe_reg.txt", "r"); @(negedge clk);
    while ($fscanf(fd, "%1b%1b%1b %h %b %h", rst_n, en, v, p, ev, ep) == 6) begin @(negedge clk); k++; chk(64'(vo), 64'(ev), $sformatf("valid, cycle=%0d reset_n,en,valid=%b%b%b", k, rst_n, en, v)); chk(64'(po), 64'(ep), $sformatf("payload, cycle=%0d reset_n,en,valid=%b%b%b", k, rst_n, en, v)); end
    chk(64'(k > 1000), 1, "vector file read"); finish_test();
  end
endmodule
// Every field gets a value made from the instruction number t and the field number n. Neighbors always differ.
module bundle_test #(parameter bit BACK = 0) ();
  `include "tb_common.svh"
  function automatic logic [31:0] g(input int t, input int n); return {t[15:0], n[7:0], 8'(t * 37 + n)}; endfunction
  function automatic edurv32_pipe_pkg::if_id_t m_if(input int t); m_if.pc = g(t, 1); m_if.instr = g(t, 2); endfunction
  function automatic edurv32_pipe_pkg::id_ex_t m_ex(input int t);
    m_ex.pc = g(t, 1); m_ex.instr = g(t, 2); m_ex.rs1_value = g(t, 3); m_ex.rs2_value = g(t, 4); m_ex.imm = g(t, 5); m_ex.rd = 5'(t); m_ex.alu_op = 4'(t); m_ex.a_sel = 2'(t); m_ex.b_sel = t[0]; m_ex.wb_sel = 2'(t); m_ex.rf_write = t[0]; m_ex.is_branch = !t[0]; m_ex.is_jal = t[0]; m_ex.is_jalr = !t[0]; m_ex.funct3 = 3'(t); m_ex.is_load = t[0]; m_ex.is_store = !t[0];
    m_ex.mem_size = 2'(t); m_ex.load_unsigned = t[0]; m_ex.base_supported = !t[0]; m_ex.base_deferred = t[0]; m_ex.base_illegal = !t[0]; m_ex.mem_supported = t[0]; m_ex.mem_illegal = !t[0]; m_ex.internal_illegal = t[0];
  endfunction
  function automatic edurv32_pipe_pkg::ex_mem_t m_me(input int t);
    m_me.pc = g(t, 1); m_me.instr = g(t, 2); m_me.result = g(t, 3); m_me.store_data = g(t, 4); m_me.next_pc = g(t, 5); m_me.rd = 5'(t); m_me.rf_write = t[0]; m_me.is_load = !t[0]; m_me.is_store = t[0]; m_me.mem_size = 2'(t); m_me.load_unsigned = !t[0]; m_me.base_supported = t[0]; m_me.base_deferred = !t[0]; m_me.base_illegal = t[0]; m_me.mem_supported = !t[0]; m_me.mem_illegal = t[0]; m_me.internal_illegal = !t[0]; m_me.target_misaligned = t[0];
  endfunction
  function automatic edurv32_pipe_pkg::mem_wb_t m_wb(input int t);
    m_wb.pc = g(t, 1); m_wb.instr = g(t, 2); m_wb.data = g(t, 3); m_wb.next_pc = g(t, 4); m_wb.rd = 5'(t); m_wb.rf_write = t[0]; m_wb.store = !t[0]; m_wb.store_addr = g(t, 5); m_wb.store_data = g(t, 6); m_wb.store_strobe = 4'(t); m_wb.supported = t[0]; m_wb.deferred = !t[0]; m_wb.illegal = t[0]; m_wb.access_misaligned = !t[0]; m_wb.target_misaligned = t[0];
  endfunction
  logic clk = 0, rst_n = 1, en = 0, v = 0, v1, v2; int t = 0, a = 0, b = 0, ea, eb, fd, k = 0; logic eva, evb;
  edurv32_pipe_pkg::if_id_t i0, q0, e0; edurv32_pipe_pkg::id_ex_t i1, q1, e1; edurv32_pipe_pkg::ex_mem_t i2, q2, e2; edurv32_pipe_pkg::mem_wb_t i3, q3, e3;
  always #5 clk = ~clk;
  assign i0 = m_if(t); assign i1 = m_ex(a); assign i2 = m_me(t); assign i3 = m_wb(a);   // the second boundary gets the instruction that is now in the first one
  generate if (!BACK) begin : gen_front edurv32_pipe_front dut (.clk_i(clk), .rst_ni(rst_n), .en_i(en), .fetch_valid_i(v), .if_id_i(i0), .if_id_valid_o(v1), .if_id_o(q0), .id_ex_i(i1), .id_ex_valid_o(v2), .id_ex_o(q1)); end
  else begin : gen_back edurv32_pipe_back dut (.clk_i(clk), .rst_ni(rst_n), .en_i(en), .id_ex_valid_i(v), .ex_mem_i(i2), .ex_mem_valid_o(v1), .ex_mem_o(q2), .mem_wb_i(i3), .mem_wb_valid_o(v2), .mem_wb_o(q3)); end endgenerate
  task automatic c(input string n, input logic [31:0] got, input logic [31:0] exp, input int tok); chk(64'(got), 64'(exp), $sformatf("cycle=%0d instruction=%0d field=%s", k, tok, n)); endtask
  initial begin
    #2 rst_n = 0; #1 chk(64'({v1, v2}), 0, "valid in reset"); @(negedge clk); rst_n = 1; fd = $fopen("vec/bundles.txt", "r");
    while ($fscanf(fd, "%b %b %d %b %d %b %d", en, v, t, eva, ea, evb, eb) == 7) begin
      @(negedge clk); k++; a = ea; b = eb; chk(64'(v1), 64'(eva), $sformatf("cycle=%0d first valid", k)); chk(64'(v2), 64'(evb), $sformatf("cycle=%0d second valid", k));
      if (!BACK && ea > 0) begin e0 = m_if(ea); c("IF/ID pc", q0.pc, e0.pc, ea); c("IF/ID instr", q0.instr, e0.instr, ea); end
      if (!BACK && eb > 0) begin e1 = m_ex(eb); c("ID/EX pc", q1.pc, e1.pc, eb); c("ID/EX instr", q1.instr, e1.instr, eb); c("ID/EX rs1", q1.rs1_value, e1.rs1_value, eb); c("ID/EX rs2", q1.rs2_value, e1.rs2_value, eb); c("ID/EX imm", q1.imm, e1.imm, eb); c("ID/EX rd", 32'(q1.rd), 32'(e1.rd), eb);
        c("ID/EX execute control", 32'({q1.alu_op, q1.a_sel, q1.b_sel, q1.wb_sel, q1.is_branch, q1.is_jal, q1.is_jalr, q1.funct3}), 32'({e1.alu_op, e1.a_sel, e1.b_sel, e1.wb_sel, e1.is_branch, e1.is_jal, e1.is_jalr, e1.funct3}), eb); c("ID/EX memory and write control", 32'({q1.rf_write, q1.is_load, q1.is_store, q1.mem_size, q1.load_unsigned}), 32'({e1.rf_write, e1.is_load, e1.is_store, e1.mem_size, e1.load_unsigned}), eb);
        c("ID/EX status", 32'({q1.base_supported, q1.base_deferred, q1.base_illegal, q1.mem_supported, q1.mem_illegal, q1.internal_illegal}), 32'({e1.base_supported, e1.base_deferred, e1.base_illegal, e1.mem_supported, e1.mem_illegal, e1.internal_illegal}), eb); end
      if (BACK && ea > 0) begin e2 = m_me(ea); c("EX/MEM pc", q2.pc, e2.pc, ea); c("EX/MEM instr", q2.instr, e2.instr, ea); c("EX/MEM result", q2.result, e2.result, ea); c("EX/MEM store_data", q2.store_data, e2.store_data, ea); c("EX/MEM next_pc", q2.next_pc, e2.next_pc, ea); c("EX/MEM rd", 32'(q2.rd), 32'(e2.rd), ea);
        c("EX/MEM control", 32'({q2.rf_write, q2.is_load, q2.is_store, q2.mem_size, q2.load_unsigned}), 32'({e2.rf_write, e2.is_load, e2.is_store, e2.mem_size, e2.load_unsigned}), ea); c("EX/MEM status", 32'({q2.base_supported, q2.base_deferred, q2.base_illegal, q2.mem_supported, q2.mem_illegal, q2.internal_illegal, q2.target_misaligned}), 32'({e2.base_supported, e2.base_deferred, e2.base_illegal, e2.mem_supported, e2.mem_illegal, e2.internal_illegal, e2.target_misaligned}), ea); end
      if (BACK && eb > 0) begin e3 = m_wb(eb); c("MEM/WB pc", q3.pc, e3.pc, eb); c("MEM/WB instr", q3.instr, e3.instr, eb); c("MEM/WB data", q3.data, e3.data, eb); c("MEM/WB next_pc", q3.next_pc, e3.next_pc, eb); c("MEM/WB rd", 32'(q3.rd), 32'(e3.rd), eb); c("MEM/WB store address", q3.store_addr, e3.store_addr, eb); c("MEM/WB store data", q3.store_data, e3.store_data, eb);
        c("MEM/WB write intent", 32'({q3.rf_write, q3.store, q3.store_strobe}), 32'({e3.rf_write, e3.store, e3.store_strobe}), eb); c("MEM/WB status", 32'({q3.supported, q3.deferred, q3.illegal, q3.access_misaligned, q3.target_misaligned}), 32'({e3.supported, e3.deferred, e3.illegal, e3.access_misaligned, e3.target_misaligned}), eb); end
    end
    chk(64'(k > 1000), 1, "vector file read"); finish_test();
  end
endmodule
module tb_front; bundle_test #(.BACK(0)) t (); endmodule
module tb_back;  bundle_test #(.BACK(1)) t (); endmodule
module tb_pipe_gate;
  `include "tb_common.svh"
  logic [6:0] i = 0; logic [4:0] rd = 0; logic [2:0] o, e; int fd;
  edurv32_pipe_commit_gate dut (.valid_i(i[6]), .illegal_i(i[5]), .deferred_i(i[4]), .access_misaligned_i(i[3]), .target_misaligned_i(i[2]), .rf_write_i(i[1]), .store_i(i[0]), .rd_i(rd), .commit_ok_o(o[2]), .rf_we_o(o[1]), .mem_we_o(o[0]));
  initial begin fd = $fopen("vec/gate.txt", "r"); while ($fscanf(fd, "%b %h %b", i, rd, e) == 3) begin #5; chk(64'(o), 64'(e), $sformatf("valid,illegal,deferred,access,target,rf,store=%b rd=%0d", i, rd)); #5; end finish_test(); end
endmodule
