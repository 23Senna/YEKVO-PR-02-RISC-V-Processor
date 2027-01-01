module edurv32_status_compose_sva (input logic supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o, is_memory_i, internal_illegal_i);
  always_comb begin
    a_onehot:   assert ($onehot0({supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o}));
    a_memory:   assert (!(is_memory_i && deferred_o));
    a_internal: assert (!internal_illegal_i || illegal_o);
  end
endmodule
bind edurv32_status_compose edurv32_status_compose_sva u_sva (.*);
module edurv32_commit_compose_sva (input logic accept_o, rf_we_o, deferred_i, illegal_i, access_misaligned_i, target_misaligned_i);
  always_comb begin
    a_accept: assert (!(accept_o && (deferred_i || illegal_i || access_misaligned_i || target_misaligned_i)));
    a_write:  assert (!rf_we_o || accept_o);
  end
endmodule
bind edurv32_commit_compose edurv32_commit_compose_sva u_sva (.*);
