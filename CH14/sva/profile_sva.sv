// The limits of Chapter 14 as assertions. They are bound only in tests that claim the hazard-free profile.
module edurv32_pipeline_profile_sva (input logic clk_i, rst_ni, fetch_valid_i, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, dmem_read_o, dmem_write_o, rf_we, redirect, input logic [31:0] dmem_raddr_o, dmem_waddr_o,
  input edurv32_pipe_pkg::if_id_t if_id_q, input edurv32_pipe_pkg::id_ex_t id_ex_d, id_ex_q, input edurv32_pipe_pkg::ex_mem_t ex_mem_q, input edurv32_pipe_pkg::mem_wb_t mem_wb_q);
  default disable iff (!rst_ni);
  logic use1, use2, reads; logic [6:0] op; logic [4:0] s1, s2;
  assign op = if_id_q.instr[6:0]; assign s1 = if_id_q.instr[19:15]; assign s2 = if_id_q.instr[24:20];
  assign reads = if_id_valid && (id_ex_d.base_supported || id_ex_d.mem_supported);   // an unhandled instruction reads nothing
  assign use1 = reads && s1 != 0 && op inside {7'h33, 7'h13, 7'h03, 7'h23, 7'h63, 7'h67}; assign use2 = reads && s2 != 0 && op inside {7'h33, 7'h23, 7'h63};
  function automatic logic hit(input logic v, w, input logic [4:0] rd); return v && w && ((use1 && rd == s1) || (use2 && rd == s2)); endfunction
  p_raw:  assert property (@(posedge clk_i) !hit(id_ex_valid, id_ex_q.rf_write || id_ex_q.is_load, id_ex_q.rd) && !hit(ex_mem_valid, ex_mem_q.rf_write || ex_mem_q.is_load, ex_mem_q.rd) && !hit(mem_wb_valid, rf_we, mem_wb_q.rd));
  p_mem:  assert property (@(posedge clk_i) dmem_read_o && dmem_write_o |-> dmem_raddr_o != dmem_waddr_o);
  p_flow: assert property (@(posedge clk_i) redirect |-> !fetch_valid_i && !if_id_valid && !id_ex_valid && !ex_mem_valid);
endmodule
bind edurv32_pipeline_core edurv32_pipeline_profile_sva u_profile (.*);
