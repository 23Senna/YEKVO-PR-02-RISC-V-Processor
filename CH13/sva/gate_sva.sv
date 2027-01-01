module edurv32_mc_commit_gate_sva (input logic commit_i, accept_i, rf_we_o, mem_write_o, pc_we_o);
  always_comb begin
    a_commit_only: assert (commit_i || !(rf_we_o || mem_write_o || pc_we_o));
    a_accept_only: assert (accept_i || !(rf_we_o || mem_write_o || pc_we_o));
  end
endmodule
bind edurv32_mc_commit_gate edurv32_mc_commit_gate_sva u_sva (.*);
