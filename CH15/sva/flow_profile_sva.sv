// The remaining limit: after a taken branch, a jump or an unhandled instruction no younger instruction may be in the pipeline (Chapter 16).
module edurv32_flow_profile_sva (input logic clk_i, rst_ni, redirect, fetch_valid_i, if_id_valid, id_ex_valid, ex_mem_valid);
  p_flow: assert property (@(posedge clk_i) disable iff (!rst_ni) redirect |-> !fetch_valid_i && !if_id_valid && !id_ex_valid && !ex_mem_valid);
endmodule
bind edurv32_hazard_core edurv32_flow_profile_sva u_flow_profile (.*);
