module edurv32_pipe_commit_gate_sva (input logic valid_i, illegal_i, deferred_i, access_misaligned_i, target_misaligned_i, rf_write_i, store_i, commit_ok_o, rf_we_o, mem_we_o, input logic [4:0] rd_i);
  always_comb begin
    a_invalid_no_rf_write:  assert final (valid_i || !rf_we_o);
    a_invalid_no_mem_write: assert final (valid_i || !mem_we_o);
    a_status_no_effect:     assert final (!(illegal_i || deferred_i || access_misaligned_i || target_misaligned_i) || !(commit_ok_o || rf_we_o || mem_we_o));
    a_x0:                   assert final (rd_i != 0 || !rf_we_o);
  end
endmodule
bind edurv32_pipe_commit_gate edurv32_pipe_commit_gate_sva u_sva (.*);
